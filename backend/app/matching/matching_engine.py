"""High-speed price-time priority matching engine implementation."""
import bisect
from dataclasses import dataclass, field
import threading
import time
from typing import Dict, List, Optional
from app.core.exceptions import OrderValidationError
from app.core.logging import logger
from app.matching.order_book import OrderBook
from app.models.enums import OrderSide, OrderStatus, OrderType
from app.models.order import Order
from app.models.trade import Trade


@dataclass(slots=True)
class MatchingResult:
    """Outcome of processing an incoming aggressive order."""
    order: Order
    trades: List[Trade] = field(default_factory=list)
    filled_quantity: int = 0
    remaining_quantity: int = 0
    matching_latency_ns: int = 0

    @property
    def is_fully_filled(self) -> bool:
        return self.remaining_quantity == 0

    @property
    def trade_count(self) -> int:
        return len(self.trades)


class MatchingEngine:
    """Thread-safe electronic matching engine executing continuous price-time priority.
    
    Price-Time Priority:
    - BUY priority: highest price first, earlier arrival sequence first for ties.
    - SELL priority: lowest price first, earlier arrival sequence first for ties.
    - Execution Price: determined by the resting maker order.
    
    Order Types:
    - LIMIT: matches resting opposite liquidity. Remaining open quantity is added to the book.
    - MARKET: matches best available liquidity immediately. Any unfilled quantity is cancelled
      if liquidity is exhausted (Immediate-or-Cancel / Fill-available semantics).
    """

    def __init__(self):
        self._books: Dict[str, OrderBook] = {}
        self._trades: List[Trade] = []
        self._trades_by_id: Dict[str, Trade] = {}
        self._trades_by_symbol: Dict[str, List[Trade]] = {}
        self._trades_by_order: Dict[str, List[Trade]] = {}
        self._last_price: Dict[str, float] = {}
        self._total_volume_by_symbol: Dict[str, int] = {}
        
        # Engine telemetry
        self._orders_processed: int = 0
        self._trades_generated: int = 0
        self._total_matching_time_ns: int = 0
        self._lock = threading.RLock()

    def get_or_create_book(self, symbol: str) -> OrderBook:
        """Retrieve existing order book or initialize a new one for symbol."""
        sym = symbol.upper().strip()
        with self._lock:
            if sym not in self._books:
                self._books[sym] = OrderBook(symbol=sym)
                self._trades_by_symbol[sym] = []
                self._total_volume_by_symbol[sym] = 0
            return self._books[sym]

    def process_order(self, order: Order) -> MatchingResult:
        """Process incoming order against order book using price-time priority.
        
        Args:
            order: Incoming Order instance (BUY or SELL, LIMIT or MARKET).
            
        Returns:
            MatchingResult containing matched trades, remaining volume, and latency.
        """
        start_ns = time.perf_counter_ns()
        book = self.get_or_create_book(order.symbol)

        with self._lock, book._lock:
            executed_trades: List[Trade] = []
            init_quantity = order.remaining_quantity

            if order.side == OrderSide.BUY:
                self._match_buy(order, book, executed_trades)
            else:
                self._match_sell(order, book, executed_trades)

            # Record trades and telemetry
            for trade in executed_trades:
                self._record_trade(trade)

            elapsed_ns = time.perf_counter_ns() - start_ns
            self._orders_processed += 1
            self._trades_generated += len(executed_trades)
            self._total_matching_time_ns += elapsed_ns

            logger.debug(
                "Processed order %s (%s %s %d) -> %d trades, %d remaining in %d ns.",
                order.order_id, order.side.value, order.order_type.value,
                order.quantity, len(executed_trades), order.remaining_quantity, elapsed_ns
            )

            return MatchingResult(
                order=order,
                trades=executed_trades,
                filled_quantity=init_quantity - order.remaining_quantity,
                remaining_quantity=order.remaining_quantity,
                matching_latency_ns=elapsed_ns,
            )

    def _match_buy(self, buy_order: Order, book: OrderBook, trades: List[Trade]) -> None:
        """Match incoming aggressive BUY order against resting ASK orders."""
        while buy_order.remaining_quantity > 0 and book._ask_prices:
            best_ask_price = book._ask_prices[0]

            # Price priority check for LIMIT orders
            if buy_order.order_type == OrderType.LIMIT and buy_order.price is not None:
                if buy_order.price < best_ask_price:
                    # Buy limit price is below lowest resting ask; crossing condition ceases
                    break

            level = book._asks.get(best_ask_price)
            if not level or level.is_empty:
                # Clean up empty level if present
                book._ask_prices.pop(0)
                book._asks.pop(best_ask_price, None)
                continue

            # Iterate FIFO through orders queued at this price level
            while level.orders and buy_order.remaining_quantity > 0:
                maker_order = level.peek_front()
                match_qty = min(buy_order.remaining_quantity, maker_order.remaining_quantity)
                exec_price = maker_order.price  # Execution price is set by resting maker order

                # Execute fill on both parties
                buy_order.fill(match_qty)
                maker_order.fill(match_qty)
                level.reduce_volume(match_qty)

                # Generate trade record
                trade = Trade(
                    symbol=book.symbol,
                    buy_order_id=buy_order.order_id,
                    sell_order_id=maker_order.order_id,
                    buyer_id=buy_order.trader_id,
                    seller_id=maker_order.trader_id,
                    quantity=match_qty,
                    execution_price=exec_price,
                    maker_order_id=maker_order.order_id,
                    taker_order_id=buy_order.order_id,
                )
                trades.append(trade)

                # If maker order is completely satisfied, remove from book
                if maker_order.is_filled:
                    level.pop_front()
                    book._orders_by_id.pop(maker_order.order_id, None)
                    book._order_to_side.pop(maker_order.order_id, None)

            # If level has been cleared out, remove it from sorted asks
            if level.is_empty:
                del book._asks[best_ask_price]
                if book._ask_prices and book._ask_prices[0] == best_ask_price:
                    book._ask_prices.pop(0)
                else:
                    idx = bisect.bisect_left(book._ask_prices, best_ask_price)
                    if idx < len(book._ask_prices) and book._ask_prices[idx] == best_ask_price:
                        book._ask_prices.pop(idx)

        # Post-match disposition of remaining incoming quantity
        if buy_order.remaining_quantity > 0:
            if buy_order.order_type == OrderType.LIMIT:
                # Resting limit order enters book on BID side
                book.add_order(buy_order)
            elif buy_order.order_type == OrderType.MARKET:
                # Market order exhausted available liquidity; cancel remaining unfilled units
                if buy_order.filled_quantity == 0:
                    buy_order.cancel()
                logger.debug(
                    "Market BUY order %s partially filled (%d/%d); remaining %d cancelled due to exhausted liquidity.",
                    buy_order.order_id, buy_order.filled_quantity, buy_order.quantity, buy_order.remaining_quantity
                )

    def _match_sell(self, sell_order: Order, book: OrderBook, trades: List[Trade]) -> None:
        """Match incoming aggressive SELL order against resting BID orders."""
        while sell_order.remaining_quantity > 0 and book._bid_prices:
            best_bid_price = book._bid_prices[-1]

            # Price priority check for LIMIT orders
            if sell_order.order_type == OrderType.LIMIT and sell_order.price is not None:
                if sell_order.price > best_bid_price:
                    # Sell limit price is above highest resting bid; crossing condition ceases
                    break

            level = book._bids.get(best_bid_price)
            if not level or level.is_empty:
                # Clean up empty level if present
                book._bid_prices.pop()
                book._bids.pop(best_bid_price, None)
                continue

            # Iterate FIFO through orders queued at this price level
            while level.orders and sell_order.remaining_quantity > 0:
                maker_order = level.peek_front()
                match_qty = min(sell_order.remaining_quantity, maker_order.remaining_quantity)
                exec_price = maker_order.price  # Execution price is set by resting maker order

                # Execute fill on both parties
                sell_order.fill(match_qty)
                maker_order.fill(match_qty)
                level.reduce_volume(match_qty)

                # Generate trade record
                trade = Trade(
                    symbol=book.symbol,
                    buy_order_id=maker_order.order_id,
                    sell_order_id=sell_order.order_id,
                    buyer_id=maker_order.trader_id,
                    seller_id=sell_order.trader_id,
                    quantity=match_qty,
                    execution_price=exec_price,
                    maker_order_id=maker_order.order_id,
                    taker_order_id=sell_order.order_id,
                )
                trades.append(trade)

                # If maker order is completely satisfied, remove from book
                if maker_order.is_filled:
                    level.pop_front()
                    book._orders_by_id.pop(maker_order.order_id, None)
                    book._order_to_side.pop(maker_order.order_id, None)

            # If level has been cleared out, remove it from sorted bids
            if level.is_empty:
                del book._bids[best_bid_price]
                if book._bid_prices and book._bid_prices[-1] == best_bid_price:
                    book._bid_prices.pop()
                else:
                    idx = bisect.bisect_left(book._bid_prices, best_bid_price)
                    if idx < len(book._bid_prices) and book._bid_prices[idx] == best_bid_price:
                        book._bid_prices.pop(idx)

        # Post-match disposition of remaining incoming quantity
        if sell_order.remaining_quantity > 0:
            if sell_order.order_type == OrderType.LIMIT:
                # Resting limit order enters book on ASK side
                book.add_order(sell_order)
            elif sell_order.order_type == OrderType.MARKET:
                # Market order exhausted available liquidity; cancel remaining unfilled units
                if sell_order.filled_quantity == 0:
                    sell_order.cancel()
                logger.debug(
                    "Market SELL order %s partially filled (%d/%d); remaining %d cancelled due to exhausted liquidity.",
                    sell_order.order_id, sell_order.filled_quantity, sell_order.quantity, sell_order.remaining_quantity
                )

    def _record_trade(self, trade: Trade) -> None:
        """Store executed trade and update real-time statistics."""
        self._trades.append(trade)
        self._trades_by_id[trade.trade_id] = trade
        
        sym = trade.symbol
        if sym not in self._trades_by_symbol:
            self._trades_by_symbol[sym] = []
            self._total_volume_by_symbol[sym] = 0
            
        self._trades_by_symbol[sym].append(trade)
        self._last_price[sym] = trade.execution_price
        self._total_volume_by_symbol[sym] += trade.quantity

    def cancel_order(self, symbol: str, order_id: str) -> Order:
        """Cancel an open resting order in the book."""
        with self._lock:
            book = self.get_or_create_book(symbol)
            return book.cancel_order(order_id)

    def get_trades(self, symbol: Optional[str] = None, limit: int = 50) -> List[Trade]:
        """Get recent trades optionally filtered by symbol."""
        with self._lock:
            if symbol:
                trades = self._trades_by_symbol.get(symbol.upper().strip(), [])
            else:
                trades = self._trades
            return list(reversed(trades[-limit:]))

    def get_trade_by_id(self, trade_id: str) -> Optional[Trade]:
        """Look up trade by trade_id."""
        with self._lock:
            return self._trades_by_id.get(trade_id)

    def get_trades_for_order(self, order_id: str) -> List[Trade]:
        """Retrieve all trades associated with a specific order ID."""
        with self._lock:
            return [t for t in self._trades if t.buy_order_id == order_id or t.sell_order_id == order_id]

    def get_market_summary(self, symbol: str) -> dict:
        """Return combined market snapshot (depth, BBO, last traded price, volume)."""
        sym = symbol.upper().strip()
        with self._lock:
            book = self.get_or_create_book(sym)
            depth = book.get_depth(levels=5)
            last_price = self._last_price.get(sym)
            volume = self._total_volume_by_symbol.get(sym, 0)

            return {
                "symbol": sym,
                "best_bid": depth["best_bid"],
                "best_ask": depth["best_ask"],
                "spread": depth["spread"],
                "last_price": last_price,
                "total_volume": volume,
                "order_count": book.order_count,
                "bids": depth["bids"],
                "asks": depth["asks"],
            }

    @property
    def telemetry(self) -> dict:
        """Engine performance metrics."""
        with self._lock:
            avg_latency_ns = (
                self._total_matching_time_ns // self._orders_processed
                if self._orders_processed > 0 else 0
            )
            return {
                "orders_processed": self._orders_processed,
                "trades_generated": self._trades_generated,
                "avg_matching_latency_ns": avg_latency_ns,
                "avg_matching_latency_us": round(avg_latency_ns / 1000, 2),
            }

    def reset(self) -> None:
        """Reset all books and trade history."""
        with self._lock:
            self._books.clear()
            self._trades.clear()
            self._trades_by_id.clear()
            self._trades_by_symbol.clear()
            self._trades_by_order.clear()
            self._last_price.clear()
            self._total_volume_by_symbol.clear()
            self._orders_processed = 0
            self._trades_generated = 0
            self._total_matching_time_ns = 0
