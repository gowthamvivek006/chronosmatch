"""Pydantic schemas for accounts and portfolios."""
from typing import Dict, Optional
from pydantic import BaseModel, Field


class AccountCreate(BaseModel):
    """Schema to initialize or seed a simulated account."""
    account_id: str = Field(..., min_length=1, max_length=50)
    initial_cash: float = Field(default=100_000.0, gt=0.0)
    initial_holdings: Optional[Dict[str, int]] = Field(default_factory=dict)


class AccountResponse(BaseModel):
    """Schema representing account status."""
    account_id: str
    cash_balance: float
    locked_cash: float
    available_cash: float
    holdings: Dict[str, int]
    locked_holdings: Dict[str, int]


class PortfolioPosition(BaseModel):
    """Holding position with valuation."""
    symbol: str
    quantity: int
    locked_quantity: int
    available_quantity: int
    last_price: Optional[float]
    market_value: float


class PortfolioResponse(BaseModel):
    """Comprehensive portfolio overview."""
    account_id: str
    cash_balance: float
    locked_cash: float
    available_cash: float
    total_market_value: float
    positions: list[PortfolioPosition]
