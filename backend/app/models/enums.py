"""Core enumeration types for trading, orders, and market states."""
from enum import Enum


class OrderSide(str, Enum):
    """Side of the order: BUY (Bid) or SELL (Ask)."""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Type of order execution."""
    LIMIT = "LIMIT"
    MARKET = "MARKET"


class OrderStatus(str, Enum):
    """Lifecycle statuses of an order."""
    PENDING = "PENDING"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"
