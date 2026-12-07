"""Seed demo data (admin user, restaurants and menus) on first start-up."""
import os
from datetime import datetime, timezone

from .database import get_db
from .security import hash_password

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@foodhub.dev")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
DEMO_EMAIL = "demo@foodhub.dev"
DEMO_PASSWORD = "demo123"

RESTAURANTS = [
    {
        "restaurant": {
            "name": "Spice Route", "description": "Classic North Indian curries, tandoor and biryanis.",
            "cuisines": ["North Indian", "Biryani"], "address": "12 MG Road", "city": "Bengaluru",
            "image": "🍛", "rating": 4.5, "delivery_time_min": 35, "cost_for_two": 600, "is_open": True,
        },
        "menu": [
            ("Butter Chicken", "Creamy tomato gravy, tandoori chicken", 320, "Mains", False, "🍗"),
            ("Paneer Tikka Masala", "Char-grilled paneer in spiced gravy", 280, "Mains", True, "🧀"),
            ("Dal Makhani", "Slow-cooked black lentils with butter", 220, "Mains", True, "🥣"),
            ("Chicken Dum Biryani", "Hyderabadi style, served with raita", 340, "Biryani", False, "🍚"),
            ("Veg Biryani", "Fragrant basmati with garden vegetables", 260, "Biryani", True, "🍚"),
            ("Garlic Naan", "Tandoor-baked, brushed with garlic butter", 60, "Breads", True, "🫓"),
            ("Gulab Jamun", "Two pieces, warm", 90, "Desserts", True, "🍮"),
        ],
    },
    {
        "restaurant": {
            "name": "Napoli Slice", "description": "Wood-fired Neapolitan pizzas and fresh pasta.",
            "cuisines": ["Italian", "Pizza"], "address": "88 Indiranagar 100ft Rd", "city": "Bengaluru",
            "image": "🍕", "rating": 4.6, "delivery_time_min": 30, "cost_for_two": 800, "is_open": True,
        },
        "menu": [
            ("Margherita", "San Marzano tomato, fior di latte, basil", 349, "Pizza", True, "🍕"),
            ("Pepperoni", "Spicy pepperoni, mozzarella", 449, "Pizza", False, "🍕"),
            ("Farmhouse", "Peppers, mushroom, onion, olives", 399, "Pizza", True, "🍕"),
            ("Penne Arrabbiata", "Spicy tomato and garlic sauce", 299, "Pasta", True, "🍝"),
            ("Chicken Alfredo", "Fettuccine in parmesan cream", 379, "Pasta", False, "🍝"),
            ("Tiramisu", "Classic mascarpone and espresso", 199, "Desserts", True, "🍰"),
        ],
    },
    {
        "restaurant": {
            "name": "Dragon Wok", "description": "Indo-Chinese favourites, noodles and dim sum.",
            "cuisines": ["Chinese", "Asian"], "address": "4 Park Street", "city": "Kolkata",
            "image": "🥡", "rating": 4.2, "delivery_time_min": 25, "cost_for_two": 500, "is_open": True,
        },
        "menu": [
            ("Hakka Noodles", "Wok-tossed with vegetables", 210, "Noodles", True, "🍜"),
            ("Chilli Chicken", "Dry, with peppers and spring onion", 280, "Starters", False, "🌶️"),
            ("Veg Manchurian", "Gravy, served hot", 230, "Starters", True, "🥟"),
            ("Chicken Dim Sum", "6 pieces, steamed", 250, "Dim Sum", False, "🥟"),
            ("Schezwan Fried Rice", "Spicy and smoky", 220, "Rice", True, "🍚"),
        ],
    },
    {
        "restaurant": {
            "name": "Burger Barn", "description": "Smash burgers, loaded fries and shakes.",
            "cuisines": ["American", "Burgers", "Fast Food"], "address": "21 Linking Road", "city": "Mumbai",
            "image": "🍔", "rating": 4.3, "delivery_time_min": 20, "cost_for_two": 450, "is_open": True,
        },
        "menu": [
            ("Classic Smash Burger", "Double patty, cheddar, house sauce", 259, "Burgers", False, "🍔"),
            ("Crispy Veg Burger", "Potato-pea patty, lettuce, mayo", 179, "Burgers", True, "🍔"),
            ("Peri Peri Fries", "Large, with dip", 129, "Sides", True, "🍟"),
            ("Chicken Wings", "6 pcs, BBQ glaze", 239, "Sides", False, "🍗"),
            ("Oreo Shake", "Thick and creamy", 169, "Drinks", True, "🥤"),
        ],
    },
    {
        "restaurant": {
            "name": "Green Bowl", "description": "Healthy salads, bowls and cold-pressed juices.",
            "cuisines": ["Healthy", "Salads"], "address": "7 Koregaon Park", "city": "Pune",
            "image": "🥗", "rating": 4.4, "delivery_time_min": 25, "cost_for_two": 550, "is_open": True,
        },
        "menu": [
            ("Quinoa Power Bowl", "Quinoa, chickpeas, avocado, tahini", 329, "Bowls", True, "🥗"),
            ("Grilled Chicken Salad", "Greens, chicken, honey mustard", 349, "Salads", False, "🥗"),
            ("Greek Salad", "Feta, olives, cucumber, tomato", 279, "Salads", True, "🥒"),
            ("Green Detox Juice", "Spinach, apple, cucumber, lemon", 149, "Drinks", True, "🧃"),
        ],
    },
    {
        "restaurant": {
            "name": "Dosa Corner", "description": "Crispy dosas, idli and filter coffee.",
            "cuisines": ["South Indian"], "address": "3 T Nagar", "city": "Chennai",
            "image": "🥞", "rating": 4.7, "delivery_time_min": 20, "cost_for_two": 300, "is_open": False,
        },
        "menu": [
            ("Masala Dosa", "With sambar and chutneys", 120, "Dosa", True, "🥞"),
            ("Idli (3 pcs)", "Steamed rice cakes", 80, "Breakfast", True, "🍘"),
            ("Medu Vada", "2 pcs, crispy", 70, "Breakfast", True, "🍩"),
            ("Filter Coffee", "Strong South Indian coffee", 50, "Drinks", True, "☕"),
        ],
    },
]


async def seed() -> None:
    db = get_db()
    now = datetime.now(timezone.utc)

    for email, password, name, role in [
        (ADMIN_EMAIL, ADMIN_PASSWORD, "Admin", "admin"),
        (DEMO_EMAIL, DEMO_PASSWORD, "Demo Customer", "customer"),
    ]:
        if not await db.users.find_one({"email": email}):
            await db.users.insert_one(
                {"name": name, "email": email, "phone": None, "password_hash": hash_password(password),
                 "role": role, "created_at": now}
            )

    if await db.restaurants.count_documents({}) > 0:
        return
    for entry in RESTAURANTS:
        result = await db.restaurants.insert_one(dict(entry["restaurant"]))
        await db.menu_items.insert_many(
            [
                {"restaurant_id": result.inserted_id, "name": n, "description": d, "price": float(p),
                 "category": c, "is_veg": v, "is_available": True, "image": img}
                for (n, d, p, c, v, img) in entry["menu"]
            ]
        )
