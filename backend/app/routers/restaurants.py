import re

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from ..database import get_db
from ..deps import require_admin
from ..schemas import RestaurantCreate, RestaurantOut, RestaurantUpdate
from ..utils import serialize, to_object_id

router = APIRouter(prefix="/api/restaurants", tags=["Restaurants"])


@router.get("", response_model=list[RestaurantOut])
async def list_restaurants(
    q: str | None = Query(None, description="Search by name, cuisine or description"),
    city: str | None = None,
    cuisine: str | None = None,
    open_only: bool = False,
    sort: str = Query("rating", pattern="^(rating|delivery_time|cost)$"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
):
    db = get_db()
    filters: dict = {}
    if city:
        filters["city"] = {"$regex": f"^{re.escape(city)}$", "$options": "i"}
    if cuisine:
        filters["cuisines"] = {"$regex": f"^{re.escape(cuisine)}$", "$options": "i"}
    if open_only:
        filters["is_open"] = True

    sort_field = {"rating": ("rating", -1), "delivery_time": ("delivery_time_min", 1), "cost": ("cost_for_two", 1)}[sort]

    async def run(query: dict) -> list[dict]:
        cursor = get_db().restaurants.find(query).sort([sort_field]).skip(skip).limit(limit)
        return [serialize(d) async for d in cursor]

    if q:
        # Fast path: text index. Fallback: case-insensitive partial match (e.g. "piz").
        results = await run({**filters, "$text": {"$search": q}})
        if not results:
            rx = {"$regex": re.escape(q), "$options": "i"}
            results = await run({**filters, "$or": [{"name": rx}, {"cuisines": rx}, {"description": rx}]})
        return results
    return await run(filters)


@router.get("/cuisines", response_model=list[str])
async def list_cuisines():
    return sorted(await get_db().restaurants.distinct("cuisines"))


@router.get("/{restaurant_id}", response_model=RestaurantOut)
async def get_restaurant(restaurant_id: str):
    doc = await get_db().restaurants.find_one({"_id": to_object_id(restaurant_id, "Restaurant")})
    if not doc:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return serialize(doc)


@router.post("", response_model=RestaurantOut, status_code=status.HTTP_201_CREATED)
async def create_restaurant(payload: RestaurantCreate, _: dict = Depends(require_admin)):
    doc = payload.model_dump()
    result = await get_db().restaurants.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize(doc)


@router.patch("/{restaurant_id}", response_model=RestaurantOut)
async def update_restaurant(restaurant_id: str, payload: RestaurantUpdate, _: dict = Depends(require_admin)):
    oid = to_object_id(restaurant_id, "Restaurant")
    changes = payload.model_dump(exclude_unset=True)
    db = get_db()
    if changes:
        await db.restaurants.update_one({"_id": oid}, {"$set": changes})
    doc = await db.restaurants.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return serialize(doc)


@router.delete("/{restaurant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_restaurant(restaurant_id: str, _: dict = Depends(require_admin)):
    oid = to_object_id(restaurant_id, "Restaurant")
    db = get_db()
    result = await db.restaurants.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    await db.menu_items.delete_many({"restaurant_id": oid})
    return Response(status_code=status.HTTP_204_NO_CONTENT)
