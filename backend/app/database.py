from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING, TEXT

from .config import settings

client: AsyncIOMotorClient | None = None
db: AsyncIOMotorDatabase | None = None


async def connect() -> None:
    global client, db
    client = AsyncIOMotorClient(settings.MONGO_URL)
    db = client[settings.DB_NAME]
    await client.admin.command("ping")
    await create_indexes(db)


async def disconnect() -> None:
    if client is not None:
        client.close()


def get_db() -> AsyncIOMotorDatabase:
    assert db is not None, "Database not initialised"
    return db


async def create_indexes(database: AsyncIOMotorDatabase) -> None:
    """Indexes for the most frequent query patterns."""
    # Users: login by email (unique)
    await database.users.create_index("email", unique=True)

    # Restaurants: full-text search + filter by city sorted by rating
    await database.restaurants.create_index(
        [("name", TEXT), ("cuisines", TEXT), ("description", TEXT)], name="restaurant_text"
    )
    await database.restaurants.create_index([("city", ASCENDING), ("rating", DESCENDING)])
    await database.restaurants.create_index("cuisines")

    # Menu items: fetch a restaurant's menu grouped by category
    await database.menu_items.create_index([("restaurant_id", ASCENDING), ("category", ASCENDING)])

    # Carts: one cart per user
    await database.carts.create_index("user_id", unique=True)

    # Orders: "my orders" newest first, and admin queue filtered by status
    await database.orders.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    await database.orders.create_index([("status", ASCENDING), ("created_at", DESCENDING)])
