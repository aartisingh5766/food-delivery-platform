"""Pydantic models used for request validation and response serialisation."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Role = Literal["customer", "admin"]
OrderStatus = Literal["placed", "confirmed", "preparing", "out_for_delivery", "delivered", "cancelled"]
PaymentMethod = Literal["cod", "card", "upi"]


# ---------- Auth / Users ----------
class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=60)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    phone: str | None = Field(None, pattern=r"^\+?[0-9]{7,15}$")


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    phone: str | None = None
    role: Role
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Restaurants ----------
class RestaurantBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: str = Field("", max_length=500)
    cuisines: list[str] = Field(default_factory=list)
    address: str = Field(..., min_length=3, max_length=200)
    city: str = Field(..., min_length=2, max_length=60)
    image: str = Field("🍽️", max_length=300, description="Emoji or image URL")
    rating: float = Field(4.0, ge=0, le=5)
    delivery_time_min: int = Field(30, ge=5, le=180)
    cost_for_two: int = Field(400, ge=0)
    is_open: bool = True


class RestaurantCreate(RestaurantBase):
    pass


class RestaurantUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=100)
    description: str | None = Field(None, max_length=500)
    cuisines: list[str] | None = None
    address: str | None = Field(None, min_length=3, max_length=200)
    city: str | None = Field(None, min_length=2, max_length=60)
    image: str | None = Field(None, max_length=300)
    rating: float | None = Field(None, ge=0, le=5)
    delivery_time_min: int | None = Field(None, ge=5, le=180)
    cost_for_two: int | None = Field(None, ge=0)
    is_open: bool | None = None


class RestaurantOut(RestaurantBase):
    id: str


# ---------- Menu ----------
class MenuItemBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: str = Field("", max_length=300)
    price: float = Field(..., gt=0, le=100000)
    category: str = Field("Mains", min_length=2, max_length=50)
    is_veg: bool = True
    is_available: bool = True
    image: str = Field("🍲", max_length=300)


class MenuItemCreate(MenuItemBase):
    pass


class MenuItemUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=100)
    description: str | None = Field(None, max_length=300)
    price: float | None = Field(None, gt=0, le=100000)
    category: str | None = Field(None, min_length=2, max_length=50)
    is_veg: bool | None = None
    is_available: bool | None = None
    image: str | None = Field(None, max_length=300)


class MenuItemOut(MenuItemBase):
    id: str
    restaurant_id: str


# ---------- Cart ----------
class CartItemAdd(BaseModel):
    menu_item_id: str
    quantity: int = Field(1, ge=1, le=20)


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=0, le=20, description="0 removes the item")


class CartLine(BaseModel):
    menu_item_id: str
    name: str
    price: float
    quantity: int
    is_veg: bool = True
    line_total: float


class CartOut(BaseModel):
    restaurant_id: str | None = None
    restaurant_name: str | None = None
    items: list[CartLine] = Field(default_factory=list)
    item_count: int = 0
    subtotal: float = 0
    delivery_fee: float = 0
    tax: float = 0
    total: float = 0


# ---------- Orders ----------
class CheckoutIn(BaseModel):
    delivery_address: str = Field(..., min_length=5, max_length=300)
    phone: str = Field(..., pattern=r"^\+?[0-9]{7,15}$")
    payment_method: PaymentMethod = "cod"
    notes: str | None = Field(None, max_length=300)


class OrderItem(BaseModel):
    menu_item_id: str
    name: str
    price: float
    quantity: int
    line_total: float


class StatusEvent(BaseModel):
    status: OrderStatus
    at: datetime


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    customer_name: str | None = None
    restaurant_id: str
    restaurant_name: str
    items: list[OrderItem]
    subtotal: float
    delivery_fee: float
    tax: float
    total: float
    status: OrderStatus
    status_history: list[StatusEvent]
    delivery_address: str
    phone: str
    payment_method: PaymentMethod
    notes: str | None = None
    created_at: datetime
    updated_at: datetime


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
