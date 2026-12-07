import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from .database import get_db
from .security import decode_token
from .utils import to_object_id

# tokenUrl powers the "Authorize" button in Swagger UI (/docs)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

CREDENTIALS_ERROR = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


async def get_user_from_token(token: str) -> dict:
    try:
        payload = decode_token(token)
    except jwt.PyJWTError:
        raise CREDENTIALS_ERROR
    user_id = payload.get("sub")
    if not user_id:
        raise CREDENTIALS_ERROR
    try:
        oid = to_object_id(user_id)
    except HTTPException:
        raise CREDENTIALS_ERROR
    user = await get_db().users.find_one({"_id": oid})
    if user is None:
        raise CREDENTIALS_ERROR
    return user


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    return await get_user_from_token(token)


async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user
