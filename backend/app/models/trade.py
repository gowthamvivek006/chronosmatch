"""Domain model representing an executed trade between two matched orders."""
from dataclasses import dataclass, field
import itertools
import time

_trade_seq = itertools.count(start=1)


@dataclass(slots=True)
class Trade:
    """Core domain model representing a matched trade execution.
    
    Uses __slots__ for minimal memory footprint and fast attribute access.
    """
    trade_id: str = field(default_factory=lambda: f"trd_{int(time.time()*1000)}_{next(_trade_seq)}")
    symbol: str = ""
    buy_order_id: str = ""
    sell_order_id: str = ""
    buyer_id: str = ""
    seller_id: str = ""
    quantity: int = 0
    execution_price: float = 0.0
    timestamp: float = field(default_factory=time.time)
    maker_order_id: str = ""
    taker_order_id: str = ""

    def __post_init__(self):
        if self.symbol:
            self.symbol = self.symbol.upper().strip()
        if self.quantity <= 0:
            raise ValueError(f"Trade quantity must be strictly positive (got {self.quantity}).")
        if self.execution_price <= 0.0:
            raise ValueError(f"Trade execution_price must be strictly positive (got {self.execution_price}).")

    @property
    def total_value(self) -> float:
        """Total transaction consideration (quantity * execution_price)."""
        return round(self.quantity * self.execution_price, 4)

    def to_dict(self) -> dict:
        """Serialize trade object to dictionary."""
        return {
            "trade_id": self.trade_id,
            "symbol": self.symbol,
            "buy_order_id": self.buy_order_id,
            "sell_order_id": self.sell_order_id,
            "buyer_id": self.buyer_id,
            "seller_id": self.seller_id,
            "quantity": self.quantity,
            "execution_price": self.execution_price,
            "total_value": self.total_value,
            "timestamp": self.timestamp,
            "maker_order_id": self.maker_order_id,
            "taker_order_id": self.taker_order_id,
        }
