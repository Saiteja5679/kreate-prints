from pydantic import BaseModel, Field, ConfigDict
from typing import Any

class ProductOut(BaseModel):
    id: int; sku: str; name: str; category: str; description: str; price: float; currency: str; image_url: str | None; variants: dict; active: bool
    model_config = ConfigDict(from_attributes=True)

class OrderItemIn(BaseModel):
    product_id: int | None = None
    product_sku: str | None = Field(default=None, min_length=2, max_length=80)
    product_name: str | None = Field(default=None, max_length=200)
    quantity: int = Field(ge=1, le=500)
    requested_total: float | None = Field(default=None, ge=0, le=10000000)
    customization: dict[str, Any] | None = None
    design_url: str | None = Field(default=None, max_length=1000)

class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=160)
    phone: str = Field(min_length=10, max_length=25)
    email: str | None = None
    address: str | None = None
    city: str | None = None
    pincode: str | None = Field(default=None, max_length=10)
    notes: str | None = None
    discount_amount: float = Field(default=0, ge=0, le=10000000)
    items: list[OrderItemIn] = Field(min_length=1, max_length=30)

class OrderStatusUpdate(BaseModel):
    status: str = Field(pattern="^(pending_confirmation|confirmed|in_production|ready|shipped|completed|cancelled)$")
