from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..schemas import CartItemAdd, CartItemUpdate, CartOut
from ..utils import to_object_id

router = APIRouter(prefix="/api/cart", tags=["Cart"])


def compute_totals(subtotal: float) -> tuple[float, float, float]:
    """Returns (delivery_fee, tax, total)."""
    if subtotal <= 0:
        return 0.0, 0.0, 0.0
    delivery_fee = 0.0 if subtotal >= settings.FREE_DELIVERY_ABOVE else settings.DELIVERY_FEE
    tax = round(subtotal * settings.TAX_RATE, 2)
    return delivery_fee, tax, round(subtotal + delivery_fee + tax, 2)


async def build_cart(user_id) -> CartOut:
    """Build the cart response using *current* menu prices / availability."""
    db = get_db()
    cart = await db.carts.find_one({"user_id": user_id})
    if not cart or not cart.get("items"):
        return CartOut()

    ids = [i["menu_item_id"] for i in cart["items"]]
    menu = {m["_id"]: m async for m in db.menu_items.find({"_id": {"$in": ids}})}
    restaurant = await db.restaurants.find_one({"_id": cart["restaurant_id"]}, {"name": 1})

    lines, subtotal, count = [], 0.0, 0
    for item in cart["items"]:
        m = menu.get(item["menu_item_id"])
        if not m or not m.get("is_available", True):
            continue  # silently drop items that were removed / became unavailable
        line_total = round(m["price"] * item["quantity"], 2)
        subtotal += line_total
        count += item["quantity"]
        lines.append(
            {
                "menu_item_id": str(m["_id"]),
                "name": m["name"],
                "price": m["price"],
                "quantity": item["quantity"],
                "is_veg": m.get("is_veg", True),
                "line_total": line_total,
            }
        )
    if not lines:
        return CartOut()
    subtotal = round(subtotal, 2)
    delivery_fee, tax, total = compute_totals(subtotal)
    return CartOut(
        restaurant_id=str(cart["restaurant_id"]),
        restaurant_name=restaurant["name"] if restaurant else None,
        items=lines,
        item_count=count,
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        tax=tax,
        total=total,
    )


@router.get("", response_model=CartOut)
async def get_cart(user: dict = Depends(get_current_user)):
    return await build_cart(user["_id"])


@router.post("/items", response_model=CartOut)
async def add_item(
    payload: CartItemAdd,
    replace: bool = Query(False, description="Clear a cart from another restaurant before adding"),
    user: dict = Depends(get_current_user),
):
    db = get_db()
    item_oid = to_object_id(payload.menu_item_id, "Menu item")
    item = await db.menu_items.find_one({"_id": item_oid})
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    if not item.get("is_available", True):
        raise HTTPException(status_code=400, detail=f"{item['name']} is currently unavailable")
    restaurant = await db.restaurants.find_one({"_id": item["restaurant_id"]}, {"is_open": 1})
    if not restaurant or not restaurant.get("is_open", True):
        raise HTTPException(status_code=400, detail="Restaurant is currently closed")

    cart = await db.carts.find_one({"user_id": user["_id"]})
    now = datetime.now(timezone.utc)

    if cart and cart.get("items") and cart["restaurant_id"] != item["restaurant_id"]:
        if not replace:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Your cart has items from another restaurant. Clear it to add this item.",
            )
        cart = None

    if not cart or not cart.get("items"):
        await db.carts.update_one(
            {"user_id": user["_id"]},
            {
                "$set": {
                    "restaurant_id": item["restaurant_id"],
                    "items": [{"menu_item_id": item_oid, "quantity": payload.quantity}],
                    "updated_at": now,
                }
            },
            upsert=True,
        )
    else:
        existing = next((i for i in cart["items"] if i["menu_item_id"] == item_oid), None)
        if existing:
            new_qty = min(existing["quantity"] + payload.quantity, 20)
            await db.carts.update_one(
                {"user_id": user["_id"], "items.menu_item_id": item_oid},
                {"$set": {"items.$.quantity": new_qty, "updated_at": now}},
            )
        else:
            await db.carts.update_one(
                {"user_id": user["_id"]},
                {"$push": {"items": {"menu_item_id": item_oid, "quantity": payload.quantity}}, "$set": {"updated_at": now}},
            )
    return await build_cart(user["_id"])


@router.patch("/items/{menu_item_id}", response_model=CartOut)
async def update_item(menu_item_id: str, payload: CartItemUpdate, user: dict = Depends(get_current_user)):
    db = get_db()
    item_oid = to_object_id(menu_item_id, "Menu item")
    now = datetime.now(timezone.utc)
    if payload.quantity == 0:
        await db.carts.update_one(
            {"user_id": user["_id"]}, {"$pull": {"items": {"menu_item_id": item_oid}}, "$set": {"updated_at": now}}
        )
    else:
        result = await db.carts.update_one(
            {"user_id": user["_id"], "items.menu_item_id": item_oid},
            {"$set": {"items.$.quantity": payload.quantity, "updated_at": now}},
        )
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Item is not in your cart")
    return await build_cart(user["_id"])


@router.delete("/items/{menu_item_id}", response_model=CartOut)
async def remove_item(menu_item_id: str, user: dict = Depends(get_current_user)):
    await get_db().carts.update_one(
        {"user_id": user["_id"]},
        {"$pull": {"items": {"menu_item_id": to_object_id(menu_item_id, "Menu item")}}},
    )
    return await build_cart(user["_id"])


@router.delete("", response_model=CartOut)
async def clear_cart(user: dict = Depends(get_current_user)):
    await get_db().carts.delete_one({"user_id": user["_id"]})
    return CartOut()
