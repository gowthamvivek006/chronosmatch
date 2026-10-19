"""PriceLevel data structure representing aggregated orders at a single price point."""
from collections import deque
from dataclasses import dataclass, field
from typing import Deque, Iterator
from app.models.order import Order


@dataclass
class PriceLevel:
    """Aggregates all active orders at a specific price point.
    
    Maintains a FIFO deque for orders ensuring O(1) appending and popping,
    and maintains cached total_volume for O(1) depth calculations.
    """
    price: float
    orders: Deque[Order] = field(default_factory=deque)
    total_volume: int = 0

    def add_order(self, order: Order) -> None:
        """Append an order to the FIFO queue at this price level."""
        self.orders.append(order)
        self.total_volume += order.remaining_quantity

    def remove_order(self, order: Order) -> bool:
        """Remove a specific order from this price level (e.g. upon cancellation)."""
        try:
            self.orders.remove(order)
            self.total_volume -= order.remaining_quantity
            return True
        except ValueError:
            return False

    def reduce_volume(self, quantity: int) -> None:
        """Decrease total cached volume by a filled quantity."""
        self.total_volume = max(0, self.total_volume - quantity)

    @property
    def order_count(self) -> int:
        """Number of active orders at this price point."""
        return len(self.orders)

    @property
    def is_empty(self) -> bool:
        """Check if price level has zero orders or zero remaining volume."""
        return len(self.orders) == 0 or self.total_volume <= 0

    def peek_front(self) -> Order | None:
        """View the earliest priority order without removing it."""
        return self.orders[0] if self.orders else None

    def pop_front(self) -> Order | None:
        """Remove and return the earliest priority order."""
        if not self.orders:
            return None
        order = self.orders.popleft()
        self.total_volume = max(0, self.total_volume - order.remaining_quantity)
        return order

    def __iter__(self) -> Iterator[Order]:
        """Iterate over orders in FIFO order."""
        return iter(self.orders)

    def to_dict(self) -> dict:
        """Return serialized summary of price level."""
        return {
            "price": self.price,
            "quantity": self.total_volume,
            "order_count": self.order_count,
        }
