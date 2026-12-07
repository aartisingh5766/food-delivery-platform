from fastapi import APIRouter, Depends, HTTPException, Response, status

from ..database import get_db
from ..deps import require_admin
from ..schemas import MenuItemCreate, MenuItemOut, MenuItemUpdate
from ..utils import serialize, to_object_id

router = APIRouter(prefix="/api", tags=["Menu"])


@router.get("/restaurants/{restaurant_id}/menu", response_model=list[MenuItemOut])
async def get_menu(restaurant_id: str, available_only: bool = False):
    oid = to_object_id(restaurant_id, "Restaurant")
    query: dict = {"restaurant_id": oid}
    if available_only:
        query["is_available"] = True
    cursor = get_db().menu_items.find(query).sort([("category", 1), ("name", 1)])
    return [serialize(d) async for d in cursor]


@router.post(
    "/restaurants/{restaurant_id}/menu", response_model=MenuItemOut, status_code=status.HTTP_201_CREATED
)
async def add_menu_item(restaurant_id: str, payload: MenuItemCreate, _: dict = Depends(require_admin)):
    oid = to_object_id(restaurant_id, "Restaurant")
    db = get_db()
    if not await db.restaurants.find_one({"_id": oid}, {"_id": 1}):
        raise HTTPException(status_code=404, detail="Restaurant not found")
    doc = {**payload.model_dump(), "restaurant_id": oid}
    result = await db.menu_items.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize(doc)


@router.patch("/menu/{item_id}", response_model=MenuItemOut)
async def update_menu_item(item_id: str, payload: MenuItemUpdate, _: dict = Depends(require_admin)):
    oid = to_object_id(item_id, "Menu item")
    db = get_db()
    changes = payload.model_dump(exclude_unset=True)
    if changes:
        await db.menu_items.update_one({"_id": oid}, {"$set": changes})
    doc = await db.menu_items.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return serialize(doc)


@router.delete("/menu/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_menu_item(item_id: str, _: dict = Depends(require_admin)):
    result = await get_db().menu_items.delete_one({"_id": to_object_id(item_id, "Menu item")})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
