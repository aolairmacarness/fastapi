from datetime import datetime
from pydantic import BaseModel, field_validator, Field


class OrderItemCreate(BaseModel):
    product_id: int
    quantity:   int = Field(..., ge=1)


class OrderCreate(BaseModel):
    items: list[OrderItemCreate]

    @field_validator("items")
    @classmethod
    def must_have_items(cls, v: list) -> list:
        if not v:
            raise ValueError("Order must contain at least one item")
        return v


class OrderItemResponse(BaseModel):
    id:           int
    product_id:   int
    product_name: str
    price:        float
    quantity:     int

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id:          int
    user_id:     int
    username:    str
    status:      str
    total_price: float
    created_at:  datetime
    items:       list[OrderItemResponse]

    model_config = {"from_attributes": True}


class MessageResponse(BaseModel):
    message: str
