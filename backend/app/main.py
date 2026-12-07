from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import database
from .config import settings
from .routers import auth, cart, menu, orders, restaurants
from .seed import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()
    if settings.SEED_DATA:
        await seed()
    yield
    await database.disconnect()


app = FastAPI(
    title="FoodHub API",
    version="1.0.0",
    description=(
        "REST API for a food ordering platform: users, restaurants, menus, cart and orders.\n\n"
        "Click **Authorize** and log in with an email/password (e.g. the seeded `demo@foodhub.dev` / `demo123`, "
        "or `admin@foodhub.dev` / `admin123` for admin endpoints)."
    ),
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Auth", "description": "Register, login and current user"},
        {"name": "Restaurants", "description": "Browse and manage restaurants"},
        {"name": "Menu", "description": "Restaurant menu items"},
        {"name": "Cart", "description": "Server-side shopping cart (one restaurant at a time)"},
        {"name": "Orders", "description": "Checkout, order history and tracking"},
        {"name": "Admin", "description": "Admin-only order management"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (auth, restaurants, menu, cart, orders):
    app.include_router(r.router)


@app.get("/api/health", tags=["Health"])
async def health():
    await database.get_db().command("ping")
    return {"status": "ok"}
