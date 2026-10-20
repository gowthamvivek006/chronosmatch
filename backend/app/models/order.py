"""Domain model for orders in ChronosMatch trading engine."""
from dataclasses import dataclass, field
import itertools
import time
import uuid
from typing import Optional
from app.core.exceptions import InvalidOrderStateError, OrderValidationError
from app.models.enums import OrderSide, OrderStatus, OrderType

# Global monotonic sequence generator for deterministic FIFO price-time priority tie-breaking
_sequence_counter = itertools.count(start=1)


@dataclass(slots=True)
class Order:
    """Core domain model representing a trading order in memory.
    
    Uses __slots__ to eliminate per-instance __dict__ memory overhead and
    accelerate attribute access on high-frequency trading paths.
    """
    order_id: str = field(default_factory=lambda: f"ord_{int(time.time()*1000)}_{next(_sequence_counter)}")
    trader_id: str = ""
    symbol: str = ""
    side: OrderSide = OrderSide.BUY
    order_type: OrderType = OrderType.LIMIT
    quantity: int = 0
    remaining_quantity: int = 0
    price: Optional[float] = None
    timestamp: float = field(default_factory=time.time)
    sequence: int = field(default_factory=lambda: next(_sequence_counter))
    status: OrderStatus = OrderStatus.PENDING

    def __post_init__(self):
        """Standardize inputs and set remaining quantity if not explicitly initialized."""
        if isinstance(self.side, str):
            self.side = OrderSide(self.side.upper())
        if isinstance(self.order_type, str):
            self.order_type = OrderType(self.order_type.upper())
        if isinstance(self.status, str):
            self.status = OrderStatus(self.status.upper())
        if self.symbol:
            self.symbol = self.symbol.upper().strip()
        if self.trader_id:
            self.trader_id = self.trader_id.strip()

        # Default remaining_quantity to full quantity if not set
        if self.remaining_quantity == 0 and self.quantity > 0:
            self.remaining_quantity = self.quantity

        self.validate()

    def validate(self) -> None:
        """Validate core domain invariants."""
        if not self.order_id or not self.order_id.strip():
            raise OrderValidationError("order_id must be a non-empty string.")
        if not self.trader_id:
            raise OrderValidationError("trader_id must be a non-empty string.")
        if not self.symbol:
            raise OrderValidationError("symbol must be specified.")
        if self.quantity <= 0:
            raise OrderValidationError(f"quantity must be strictly positive (got {self.quantity}).")
        if self.remaining_quantity < 0 or self.remaining_quantity > self.quantity:
            raise OrderValidationError(
                f"remaining_quantity ({self.remaining_quantity}) must be between 0 and quantity ({self.quantity})."
            )

        # LIMIT orders strictly require price > 0
        if self.order_type == OrderType.LIMIT:
            if self.price is None or self.price <= 0.0:
                raise OrderValidationError(
                    f"LIMIT orders require price > 0 (got {self.price})."
                )
        elif self.order_type == OrderType.MARKET:
            # MARKET orders can have None or 0.0 price initially
            if self.price is not None and self.price < 0.0:
                raise OrderValidationError(f"MARKET order price cannot be negative (got {self.price}).")

    @property
    def is_filled(self) -> bool:
        """Check if order is completely filled."""
        return self.remaining_quantity == 0

    @property
    def is_active(self) -> bool:
        """Check if order can currently participate in matching."""
        return self.status in (OrderStatus.PENDING, OrderStatus.PARTIALLY_FILLED) and self.remaining_quantity > 0

    @property
    def filled_quantity(self) -> int:
        """Calculate quantity executed so far."""
        return self.quantity - self.remaining_quantity

    def fill(self, fill_qty: int) -> int:
        """Apply a partial or full execution fill to this order.
        
        Args:
            fill_qty: Number of units matched and executed.
            
        Returns:
            Remaining unfilled quantity after the fill.
        """
        if not self.is_active:
            raise InvalidOrderStateError(
                f"Cannot fill order '{self.order_id}' in inactive status '{self.status.value}'."
            )
        if fill_qty <= 0:
            raise OrderValidationError(f"fill_qty must be positive (got {fill_qty}).")
        if fill_qty > self.remaining_quantity:
            raise OrderValidationError(
                f"Cannot fill {fill_qty} units; only {self.remaining_quantity} units remaining."
            )

        self.remaining_quantity -= fill_qty
        if self.remaining_quantity == 0:
            self.status = OrderStatus.FILLED
        else:
            self.status = OrderStatus.PARTIALLY_FILLED
        return self.remaining_quantity

    def cancel(self) -> None:
        """Cancel remaining open quantity of the order."""
        if self.status == OrderStatus.FILLED:
            raise InvalidOrderStateError(f"Cannot cancel completely filled order '{self.order_id}'.")
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderStateError(f"Order '{self.order_id}' is already cancelled.")
        if self.status == OrderStatus.REJECTED:
            raise InvalidOrderStateError(f"Cannot cancel rejected order '{self.order_id}'.")

        self.status = OrderStatus.CANCELLED

    def reject(self, reason: str = "") -> None:
        """Transition order to REJECTED."""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError(
                f"Cannot reject order '{self.order_id}' with status '{self.status.value}'."
            )
        self.status = OrderStatus.REJECTED

    def to_dict(self) -> dict:
        """Serialize slotted instance to standard dictionary."""
        return {
            "order_id": self.order_id,
            "trader_id": self.trader_id,
            "symbol": self.symbol,
            "side": self.side.value,
            "order_type": self.order_type.value,
            "quantity": self.quantity,
            "remaining_quantity": self.remaining_quantity,
            "filled_quantity": self.filled_quantity,
            "price": self.price,
            "timestamp": self.timestamp,
            "sequence": self.sequence,
            "status": self.status.value,
        }
