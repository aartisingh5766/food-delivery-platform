import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class Settings:
    MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    DB_NAME: str = os.getenv("DB_NAME", "food_delivery")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev-secret-change-me")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    CORS_ORIGINS: list[str] = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if o.strip()
    ]
    SEED_DATA: bool = os.getenv("SEED_DATA", "true").lower() == "true"
    # Built React app served by FastAPI in production (ignored if the folder has no index.html)
    FRONTEND_DIST: str = os.getenv(
        "FRONTEND_DIST", str(Path(__file__).resolve().parents[2] / "frontend" / "dist")
    )

    # Pricing rules
    DELIVERY_FEE: float = 40.0
    FREE_DELIVERY_ABOVE: float = 500.0
    TAX_RATE: float = 0.05


settings = Settings()
