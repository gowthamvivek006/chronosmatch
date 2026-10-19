"""In-memory limit order book maintaining bids and asks with price-time priority."""
import bisect
import threading
from typing import Dict, List, Optional
from app.core.exceptions import OrderNotFoundError, OrderValidationError
from app.core.logging import logger
from app.matching.price_level import PriceLevel
from app.models.enums import OrderSide, OrderStatus, OrderType
from app.models.order import Order


class OrderBook:
    """Thread-safe, in-memory limit order book for a single trading symbol.
    
    Architecture:
    - Bids: PriceLevel dict + ascending price array (best bid is last element).
    - Asks: PriceLevel dict + ascending price array (best ask is first element).
    - Price insertion is logarithmic O(log K) via bisect; order queueing is O(1) via deque.
    - Order cancellation is O(1) via order-to-level mapping.
    """

    def __init__(self, symbol: str):
        self.symbol = symbol.upper().strip()
        self._bids: Dict[float, PriceLevel] = {}
        self._asks: Dict[float, PriceLevel] = {}
        
        # Sorted price arrays (both sorted ascending)
        # Bids: max price at index -1
        # Asks: min price at index 0
        self._bid_prices: List[float] = []
        self._ask_prices: List[float] = []

        # O(1) order lookup
        self._orders_by_id: Dict[str, Order] = {}
        self._order_to_side: Dict[str, OrderSide] = {}

        # Re-entrant lock for thread safety
        self._lock = threading.RLock()

    def add_order(self, order: Order) -> bool:
        """Add an active limit order into the appropriate side of the book."""
        with self._lock:
            if order.symbol != self.symbol:
                raise OrderValidationError(
                    f"Order symbol '{order.symbol}' does not match book symbol '{self.symbol}'."
                )
            if not order.is_active:
                raise OrderValidationError(
                    f"Cannot add inactive order '{order.order_id}' (status: {order.status.value})."
                )
            if order.order_type != OrderType.LIMIT or order.price is None:
                raise OrderValidationError(
                    f"Only LIMIT orders with explicit prices can be placed into the resting book."
                )
            if order.order_id in self._orders_by_id:
                raise OrderValidationError(
                    f"Order with ID '{order.order_id}' already exists in order book."
                )

            price = order.price
            if order.side == OrderSide.BUY:
                if price not in self._bids:
                    self._bids[price] = PriceLevel(price=price)
                    bisect.insort(self._bid_prices, price)
                self._bids[price].add_order(order)
            else:
                if price not in self._asks:
                    self._asks[price] = PriceLevel(price=price)
                    bisect.insort(self._ask_prices, price)
                self._asks[price].add_order(order)

            self._orders_by_id[order.order_id] = order
            self._order_to_side[order.order_id] = order.side
            logger.debug(
                "Added order %s [%s %d @ %.2f] to %s book.",
                order.order_id, order.side.value, order.remaining_quantity, price, self.symbol
            )
            return True

    def cancel_order(self, order_id: str) -> Order:
        """Cancel an open order and remove it from the resting order book."""
        with self._lock:
            order = self._orders_by_id.get(order_id)
            if not order:
                raise OrderNotFoundError(order_id)

            # Trigger state transition in order model
            order.cancel()

            # Remove from appropriate price level
            side = self._order_to_side[order_id]
            price = order.price

            if side == OrderSide.BUY and price in self._bids:
                level = self._bids[price]
                level.remove_order(order)
                if level.is_empty:
                    del self._bids[price]
                    idx = bisect.bisect_left(self._bid_prices, price)
                    if idx < len(self._bid_prices) and self._bid_prices[idx] == price:
                        self._bid_prices.pop(idx)
            elif side == OrderSide.SELL and price in self._asks:
                level = self._asks[price]
                level.remove_order(order)
                if level.is_empty:
                    del self._asks[price]
                    idx = bisect.bisect_left(self._ask_prices, price)
                    if idx < len(self._ask_prices) and self._ask_prices[idx] == price:
                        self._ask_prices.pop(idx)

            # Clean tracking dictionaries
            del self._orders_by_id[order_id]
            del self._order_to_side[order_id]

            logger.info("Cancelled order %s from %s order book.", order_id, self.symbol)
            return order

    def get_best_bid(self) -> Optional[float]:
        """Return highest active bid price, or None if no bids exist."""
        with self._lock:
            return self._bid_prices[-1] if self._bid_prices else None

    def get_best_ask(self) -> Optional[float]:
        """Return lowest active ask price, or None if no asks exist."""
        with self._lock:
            return self._ask_prices[0] if self._ask_prices else None

    def get_spread(self) -> Optional[float]:
        """Calculate current bid-ask spread: (best_ask - best_bid)."""
        with self._lock:
            best_bid = self.get_best_bid()
            best_ask = self.get_best_ask()
            if best_bid is not None and best_ask is not None:
                return round(best_ask - best_bid, 4)
            return None

    def get_orders_at_price(self, side: OrderSide, price: float) -> List[Order]:
        """Retrieve all active orders queued at a specific price level."""
        with self._lock:
            price_map = self._bids if side == OrderSide.BUY else self._asks
            level = price_map.get(price)
            return list(level.orders) if level else []

    def get_depth(self, levels: int = 5) -> dict:
        """Return the top N levels of depth on both Bid and Ask sides."""
        with self._lock:
            depth_bids = []
            # Bids: take from largest price downwards (last elements reversed)
            for p in reversed(self._bid_prices[-levels:]):
                if p in self._bids and not self._bids[p].is_empty:
                    depth_bids.append(self._bids[p].to_dict())

            depth_asks = []
            # Asks: take from smallest price upwards (first elements)
            for p in self._ask_prices[:levels]:
                if p in self._asks and not self._asks[p].is_empty:
                    depth_asks.append(self._asks[p].to_dict())

            return {
                "symbol": self.symbol,
                "best_bid": self.get_best_bid(),
                "best_ask": self.get_best_ask(),
                "spread": self.get_spread(),
                "total_bid_volume": self.total_bid_volume,
                "total_ask_volume": self.total_ask_volume,
                "bids": depth_bids,
                "asks": depth_asks,
            }

    def remove_completed_orders(self) -> int:
        """Purge any inactive (FILLED, CANCELLED, REJECTED) orders from the book."""
        with self._lock:
            removed = 0
            to_remove = [
                oid for oid, order in self._orders_by_id.items()
                if not order.is_active
            ]
            for oid in to_remove:
                order = self._orders_by_id.pop(oid)
                side = self._order_to_side.pop(oid, None)
                price = order.price
                if side == OrderSide.BUY and price in self._bids:
                    self._bids[price].remove_order(order)
                    if self._bids[price].is_empty:
                        del self._bids[price]
                        idx = bisect.bisect_left(self._bid_prices, price)
                        if idx < len(self._bid_prices) and self._bid_prices[idx] == price:
                            self._bid_prices.pop(idx)
                elif side == OrderSide.SELL and price in self._asks:
                    self._asks[price].remove_order(order)
                    if self._asks[price].is_empty:
                        del self._asks[price]
                        idx = bisect.bisect_left(self._ask_prices, price)
                        if idx < len(self._ask_prices) and self._ask_prices[idx] == price:
                            self._ask_prices.pop(idx)
                removed += 1
            return removed

    def get_order(self, order_id: str) -> Optional[Order]:
        """Look up order by ID."""
        with self._lock:
            return self._orders_by_id.get(order_id)

    @property
    def total_bid_volume(self) -> int:
        """Total cumulative shares queued on the bid side."""
        with self._lock:
            return sum(level.total_volume for level in self._bids.values())

    @property
    def total_ask_volume(self) -> int:
        """Total cumulative shares queued on the ask side."""
        with self._lock:
            return sum(level.total_volume for level in self._asks.values())

    @property
    def order_count(self) -> int:
        """Total number of resting orders in the book."""
        with self._lock:
            return len(self._orders_by_id)

    @property
    def is_empty(self) -> bool:
        """True if book has no bids and no asks."""
        with self._lock:
            return len(self._orders_by_id) == 0

    def clear(self) -> None:
        """Wipe all resting orders and reset book state."""
        with self._lock:
            self._bids.clear()
            self._asks.clear()
            self._bid_prices.clear()
            self._ask_prices.clear()
            self._orders_by_id.clear()
            self._order_to_side.clear()
