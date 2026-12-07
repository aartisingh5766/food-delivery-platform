from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pymongo.errors import DuplicateKeyError

from ..database import get_db
from ..deps import get_current_user
from ..schemas import TokenOut, UserCreate, UserLogin, UserOut
from ..security import create_access_token, hash_password, verify_password
from ..utils import serialize

router = APIRouter(prefix="/api/auth", tags=["Auth"])


def _user_out(user: dict) -> UserOut:
    data = serialize(user)
    data.pop("password_hash", None)
    return UserOut(**data)


def _token_for(user: dict) -> TokenOut:
    token = create_access_token(str(user["_id"]), user["role"])
    return TokenOut(access_token=token, user=_user_out(user))


async def _authenticate(email: str, password: str) -> dict:
    user = await get_db().users.find_one({"email": email.lower()})
    if not user or not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    return user


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate):
    """Create a customer account and return an access token."""
    doc = {
        "name": payload.name.strip(),
        "email": payload.email.lower(),
        "phone": payload.phone,
        "password_hash": hash_password(payload.password),
        "role": "customer",
        "created_at": datetime.now(timezone.utc),
    }
    try:
        result = await get_db().users.insert_one(doc)
    except DuplicateKeyError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
    doc["_id"] = result.inserted_id
    return _token_for(doc)


@router.post("/login", response_model=TokenOut)
async def login(payload: UserLogin):
    """JSON login used by the React app."""
    return _token_for(await _authenticate(payload.email, payload.password))


@router.post("/token", response_model=TokenOut, include_in_schema=True)
async def token(form: OAuth2PasswordRequestForm = Depends()):
    """OAuth2 form login — used by the **Authorize** button in Swagger UI (username = email)."""
    return _token_for(await _authenticate(form.username, form.password))


@router.get("/me", response_model=UserOut)
async def me(user: dict = Depends(get_current_user)):
    return _user_out(user)
