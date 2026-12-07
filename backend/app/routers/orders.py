from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect, status

from ..database import get_db
from ..deps import get_current_user, get_user_from_token, require_admin
from ..realtime import ADMIN_CHANNEL, manager, order_channel
from ..schemas import CheckoutIn, OrderOut, OrderStatus, OrderStatusUpdate
from ..utils import serialize, to_object_id
from .cart import build_cart

router = APIRouter(prefix="/api", tags=["Orders"])

# Allowed status transitions (admin side)
TRANSITIONS: dict[str, set[str]] = {
    "placed": {"confirmed", "cancelled"},
    "confirmed": {"preparing", "cancelled"},
    "preparing": {"out_for_delivery"},
    "out_for_delivery": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}


def order_out(doc: dict) -> OrderOut:
    return OrderOut(**serialize(doc))


async def _publish(order: OrderOut, event: str) -> None:
    payload = {"event": event, "order": order.model_dump(mode="json")}
    await manager.broadcast(order_channel(order.id), payload)
    await manager.broadcast(ADMIN_CHANNEL, payload)


async def _get_order_for(order_id: str, user: dict) -> dict:
    doc = await get_db().orders.find_one({"_id": to_object_id(order_id, "Order")})
    if not doc or (user["role"] != "admin" and doc["user_id"] != user["_id"]):
        raise HTTPException(status_code=404, detail="Order not found")
    return doc


# ---------------- Customer ----------------
@router.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED, tags=["Orders"])
async def checkout(payload: CheckoutIn, user: dict = Depends(get_current_user)):
    """Place an order from the current cart. Prices are re-read from the menu on the server."""
    db = get_db()
    cart = await build_cart(user["_id"])
    if not cart.items:
        raise HTTPException(status_code=400, detail="Your cart is empty")
    restaurant = await db.restaurants.find_one({"_id": to_object_id(cart.restaurant_id)})
    if not restaurant or not restaurant.get("is_open", True):
        raise HTTPException(status_code=400, detail="Restaurant is currently closed")

    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user["_id"],
        "customer_name": user["name"],
        "restaurant_id": restaurant["_id"],
        "restaurant_name": restaurant["name"],
        "items": [
            {
                "menu_item_id": i.menu_item_id,
                "name": i.name,
                "price": i.price,
                "quantity": i.quantity,
                "line_total": i.line_total,
            }
            for i in cart.items
        ],
        "subtotal": cart.subtotal,
        "delivery_fee": cart.delivery_fee,
        "tax": cart.tax,
        "total": cart.total,
        "status": "placed",
        "status_history": [{"status": "placed", "at": now}],
        "delivery_address": payload.delivery_address,
        "phone": payload.phone,
        "payment_method": payload.payment_method,
        "notes": payload.notes,
        "created_at": now,
        "updated_at": now,
    }
    result = await db.orders.insert_one(doc)
    doc["_id"] = result.inserted_id
    await db.carts.delete_one({"user_id": user["_id"]})
    order = order_out(doc)
    await manager.broadcast(ADMIN_CHANNEL, {"event": "order_created", "order": order.model_dump(mode="json")})
    return order


@router.get("/orders", response_model=list[OrderOut])
async def my_orders(user: dict = Depends(get_current_user), limit: int = Query(50, ge=1, le=200)):
    cursor = get_db().orders.find({"user_id": user["_id"]}).sort("created_at", -1).limit(limit)
    return [order_out(d) async for d in cursor]


@router.get("/orders/{order_id}", response_model=OrderOut)
async def get_order(order_id: str, user: dict = Depends(get_current_user)):
    return order_out(await _get_order_for(order_id, user))


@router.post("/orders/{order_id}/cancel", response_model=OrderOut)
async def cancel_order(order_id: str, user: dict = Depends(get_current_user)):
    """Customers can cancel only while the order is still 'placed'."""
    doc = await _get_order_for(order_id, user)
    if doc["status"] != "placed":
        raise HTTPException(status_code=400, detail="Order can no longer be cancelled")
    return await _set_status(doc, "cancelled")


# ---------------- Admin ----------------
@router.get("/admin/orders", response_model=list[OrderOut], tags=["Admin"])
async def all_orders(
    status_filter: OrderStatus | None = Query(None, alias="status"),
    limit: int = Query(100, ge=1, le=500),
    _: dict = Depends(require_admin),
):
    query = {"status": status_filter} if status_filter else {}
    cursor = get_db().orders.find(query).sort("created_at", -1).limit(limit)
    return [order_out(d) async for d in cursor]


@router.get("/admin/stats", tags=["Admin"])
async def stats(_: dict = Depends(require_admin)):
    db = get_db()
    pipeline = [{"$group": {"_id": "$status", "count": {"$sum": 1}, "revenue": {"$sum": "$total"}}}]
    by_status = {r["_id"]: {"count": r["count"], "revenue": round(r["revenue"], 2)} async for r in db.orders.aggregate(pipeline)}
    return {
        "orders_by_status": by_status,
        "total_orders": sum(v["count"] for v in by_status.values()),
        "revenue": round(sum(v["revenue"] for k, v in by_status.items() if k != "cancelled"), 2),
        "restaurants": await db.restaurants.count_documents({}),
        "customers": await db.users.count_documents({"role": "customer"}),
    }


@router.patch("/orders/{order_id}/status", response_model=OrderOut, tags=["Admin"])
async def update_status(order_id: str, payload: OrderStatusUpdate, admin: dict = Depends(require_admin)):
    doc = await _get_order_for(order_id, admin)
    if payload.status not in TRANSITIONS[doc["status"]]:
        raise HTTPException(
            status_code=400, detail=f"Cannot move order from '{doc['status']}' to '{payload.status}'"
        )
    return await _set_status(doc, payload.status)


async def _set_status(doc: dict, new_status: str) -> OrderOut:
    now = datetime.now(timezone.utc)
    updated = await get_db().orders.find_one_and_update(
        {"_id": doc["_id"], "status": doc["status"]},  # optimistic concurrency guard
        {"$set": {"status": new_status, "updated_at": now}, "$push": {"status_history": {"status": new_status, "at": now}}},
        return_document=True,
    )
    if not updated:
        raise HTTPException(status_code=409, detail="Order was updated by someone else, please refresh")
    order = order_out(updated)
    await _publish(order, "order_updated")
    return order


# ---------------- Real-time (WebSocket) ----------------
@router.websocket("/ws/orders/{order_id}")
async def order_updates(websocket: WebSocket, order_id: str, token: str = Query(...)):
    """Push live status updates for one order. Connect with `?token=<JWT>`."""
    try:
        user = await get_user_from_token(token)
        doc = await _get_order_for(order_id, user)
    except HTTPException:
        await websocket.close(code=4401)
        return
    channel = order_channel(order_id)
    await manager.connect(channel, websocket)
    await websocket.send_json({"event": "snapshot", "order": order_out(doc).model_dump(mode="json")})
    try:
        while True:
            await websocket.receive_text()  # keep-alive pings from client
    except WebSocketDisconnect:
        await manager.disconnect(channel, websocket)


@router.websocket("/ws/admin")
async def admin_updates(websocket: WebSocket, token: str = Query(...)):
    """Admin feed: new orders and every status change."""
    try:
        user = await get_user_from_token(token)
    except HTTPException:
        await websocket.close(code=4401)
        return
    if user.get("role") != "admin":
        await websocket.close(code=4403)
        return
    await manager.connect(ADMIN_CHANNEL, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(ADMIN_CHANNEL, websocket)
