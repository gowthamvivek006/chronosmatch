"""Pydantic schemas for order creation, responses, and validation."""
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from app.models.enums import OrderSide, OrderStatus, OrderType


class OrderCreate(BaseModel):
    """Schema for incoming order placement request."""
    trader_id: str = Field(..., min_length=1, max_length=50, description="Unique account or trader identifier")
    symbol: str = Field(..., min_length=1, max_length=15, description="Stock ticker symbol (e.g., INFY, TCS)")
    side: OrderSide = Field(..., description="Order side: BUY or SELL")
    order_type: OrderType = Field(default=OrderType.LIMIT, description="Order type: LIMIT or MARKET")
    quantity: int = Field(..., gt=0, description="Order quantity (must be strictly positive integer)")
    price: Optional[float] = Field(default=None, description="Limit price (mandatory for LIMIT orders, must be > 0)")

    @field_validator("symbol")
    @classmethod
    def normalize_symbol(cls, v: str) -> str:
        clean = v.strip().upper()
        if not clean.isalnum():
            raise ValueError("symbol must contain only alphanumeric characters.")
        return clean

    @field_validator("trader_id")
    @classmethod
    def clean_trader_id(cls, v: str) -> str:
        clean = v.strip()
        if not clean:
            raise ValueError("trader_id cannot be blank.")
        return clean

    @model_validator(mode="after")
    def validate_price_for_order_type(self) -> "OrderCreate":
        if self.order_type == OrderType.LIMIT:
            if self.price is None or self.price <= 0.0:
                raise ValueError("LIMIT orders require a price strictly greater than 0.")
        elif self.order_type == OrderType.MARKET:
            if self.price is not None and self.price < 0.0:
                raise ValueError("MARKET order price cannot be negative.")
        return self

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "trader_id": "trader_alice",
                "symbol": "INFY",
                "side": "BUY",
                "order_type": "LIMIT",
                "quantity": 100,
                "price": 500.0,
            }
        }
    )


class OrderResponse(BaseModel):
    """Schema for order representations in API responses."""
    order_id: str
    trader_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int
    remaining_quantity: int
    filled_quantity: int
    price: Optional[float]
    timestamp: float
    sequence: int
    status: OrderStatus

    model_config = ConfigDict(from_attributes=True)


class OrderCancelResponse(BaseModel):
    """Response confirming order cancellation."""
    order_id: str
    symbol: str
    status: OrderStatus
    remaining_quantity: int
    message: str
