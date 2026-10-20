"""Pydantic schemas for trade responses."""
from pydantic import BaseModel, ConfigDict


class TradeResponse(BaseModel):
    """Schema for trade execution representation."""
    trade_id: str
    symbol: str
    buy_order_id: str
    sell_order_id: str
    buyer_id: str
    seller_id: str
    quantity: int
    execution_price: float
    total_value: float
    timestamp: float
    maker_order_id: str
    taker_order_id: str

    model_config = ConfigDict(from_attributes=True)
