"""Orchestration service combining matching engine, portfolio service, and persistence."""
import threading
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.core.exceptions import OrderNotFoundError, OrderValidationError
from app.core.logging import logger
from app.database.repository import DatabaseRepository
from app.matching.matching_engine import MatchingEngine, MatchingResult
from app.models.enums import OrderSide, OrderStatus, OrderType
from app.models.order import Order
from app.models.trade import Trade
from app.schemas.order import OrderCancelResponse, OrderCreate, OrderResponse
from app.services.portfolio_service import PortfolioService


class OrderService:
    """Core trading service coordinating validation, portfolio collateral, execution, and persistence."""

    def __init__(
        self,
        matching_engine: Optional[MatchingEngine] = None,
        portfolio_service: Optional[PortfolioService] = None,
    ):
        self.engine = matching_engine or MatchingEngine()
        self.portfolio = portfolio_service or PortfolioService()
        self._orders_by_id: Dict[str, Order] = {}
        self._lock = threading.RLock()

    def place_order(self, request: OrderCreate, db: Optional[Session] = None) -> OrderResponse:
        """Validate, reserve collateral, execute through matching engine, settle, and persist."""
        with self._lock:
            # 1. Instantiate domain order
            order = Order(
                trader_id=request.trader_id,
                symbol=request.symbol,
                side=request.side,
                order_type=request.order_type,
                quantity=request.quantity,
                price=request.price,
            )

            # 2. Get reference price for market orders
            market_summary = self.engine.get_market_summary(order.symbol)
            ref_price = market_summary.get("last_price") or (
                market_summary.get("best_ask") if order.side == OrderSide.BUY else market_summary.get("best_bid")
            )
            if not ref_price or ref_price <= 0:
                from app.core.companies import get_reference_price
                ref_price = get_reference_price(order.symbol)

            # 3. Reserve collateral (cash or holdings)
            self.portfolio.validate_and_reserve(order, estimated_market_price=ref_price)
            self._orders_by_id[order.order_id] = order

            # 4. Execute through matching engine hot path
            result: MatchingResult = self.engine.process_order(order)

            # 5. Settle all generated trades in portfolio
            for trade in result.trades:
                buy_order = self._orders_by_id.get(trade.buy_order_id, order)
                sell_order = self._orders_by_id.get(trade.sell_order_id, order)
                self.portfolio.settle_trade(trade, buy_order, sell_order)

                if db:
                    DatabaseRepository.save_trade(db, trade)

            # 6. If market order had unfilled remainder, release the unfulfilled reserved cash/shares
            if order.order_type == OrderType.MARKET and order.remaining_quantity > 0:
                self.portfolio.release_reservation(order)

            # 7. Asynchronously or post-match persist to database
            if db:
                DatabaseRepository.save_order(db, order)
                DatabaseRepository.sync_account(db, self.portfolio.get_account(order.trader_id))

            logger.info(
                "Order placed %s: %s %s %d %s @ %s (Remaining: %d, Trades: %d)",
                order.order_id, order.side.value, order.order_type.value,
                order.quantity, order.symbol, str(order.price),
                order.remaining_quantity, len(result.trades)
            )

            return OrderResponse(
                order_id=order.order_id,
                trader_id=order.trader_id,
                symbol=order.symbol,
                side=order.side,
                order_type=order.order_type,
                quantity=order.quantity,
                remaining_quantity=order.remaining_quantity,
                filled_quantity=order.filled_quantity,
                price=order.price,
                timestamp=order.timestamp,
                sequence=order.sequence,
                status=order.status,
            )

    def cancel_order(self, order_id: str, db: Optional[Session] = None) -> OrderCancelResponse:
        """Cancel an open resting order and release reserved collateral."""
        with self._lock:
            order = self._orders_by_id.get(order_id)
            if not order:
                raise OrderNotFoundError(order_id)

            if not order.is_active:
                from app.core.exceptions import InvalidOrderStateError
                raise InvalidOrderStateError(
                    f"Cannot cancel order '{order_id}' with status '{order.status.value}'."
                )

            # 1. Cancel in resting book
            cancelled_order = self.engine.cancel_order(order.symbol, order_id)

            # 2. Unlock reserved collateral
            self.portfolio.release_reservation(cancelled_order)

            # 3. Persist cancellation
            if db:
                DatabaseRepository.save_order(db, cancelled_order)
                DatabaseRepository.sync_account(db, self.portfolio.get_account(order.trader_id))

            logger.info("Order %s successfully cancelled.", order_id)
            return OrderCancelResponse(
                order_id=cancelled_order.order_id,
                symbol=cancelled_order.symbol,
                status=cancelled_order.status,
                remaining_quantity=cancelled_order.remaining_quantity,
                message="Order successfully cancelled.",
            )

    def get_order(self, order_id: str) -> Order:
        """Look up order by ID."""
        with self._lock:
            order = self._orders_by_id.get(order_id)
            if not order:
                raise OrderNotFoundError(order_id)
            return order

    def get_orders(
        self,
        symbol: Optional[str] = None,
        trader_id: Optional[str] = None,
        limit: int = 50,
    ) -> List[Order]:
        """List active and recent orders, optionally filtered by symbol or trader_id."""
        with self._lock:
            orders = list(self._orders_by_id.values())
            if symbol:
                sym_upper = symbol.upper().strip()
                orders = [o for o in orders if o.symbol == sym_upper]
            if trader_id:
                tid = trader_id.strip()
                orders = [o for o in orders if o.trader_id == tid]
            return list(reversed(orders[-limit:]))

    def get_order_book(self, symbol: str) -> dict:
        """Retrieve live order book depth and spread."""
        book = self.engine.get_or_create_book(symbol)
        return book.get_depth(levels=10)

    def get_market_summary(self, symbol: str) -> dict:
        """Retrieve aggregated market overview."""
        return self.engine.get_market_summary(symbol)

    def get_trades(self, symbol: Optional[str] = None, limit: int = 50) -> List[Trade]:
        """Retrieve recent executed trades."""
        return self.engine.get_trades(symbol=symbol, limit=limit)

    def get_trade_by_id(self, trade_id: str) -> Optional[Trade]:
        """Retrieve single trade by ID."""
        return self.engine.get_trade_by_id(trade_id)

    def get_portfolio(self, account_id: str) -> dict:
        """Retrieve user portfolio with current market prices applied."""
        from app.core.config import settings
        from app.core.companies import get_reference_price
        current_prices = {
            sym: self.engine.get_market_summary(sym).get("last_price") or get_reference_price(sym)
            for sym in settings.SUPPORTED_SYMBOLS
        }
        return self.portfolio.get_portfolio_summary(account_id, current_prices=current_prices)

    def seed_liquidity(
        self,
        symbol: str,
        levels: int = 5,
        base_price: Optional[float] = None,
        force: bool = False,
    ) -> dict:
        """Seed resting bid and ask orders around reference price to provide immediate Level 2 market depth."""
        sym = symbol.upper().strip()
        book = self.engine.get_or_create_book(sym)

        # If not forcing, check if liquidity already exists
        if not force and (book.get_best_bid() is not None or book.get_best_ask() is not None):
            return {
                "symbol": sym,
                "status": "already_populated",
                "best_bid": book.get_best_bid(),
                "best_ask": book.get_best_ask(),
                "spread": book.get_spread(),
                "bids_count": len(book._bids),
                "asks_count": len(book._asks),
            }

        from app.core.companies import get_reference_price
        ref_price = base_price if (base_price and base_price > 0) else get_reference_price(sym)

        # Ensure market maker accounts exist with abundant funds
        self.portfolio.get_or_create_account(
            "market_maker_bid",
            initial_cash=100_000_000.0,
            initial_holdings={sym: 50_000},
        )
        self.portfolio.get_or_create_account(
            "market_maker_ask",
            initial_cash=100_000_000.0,
            initial_holdings={sym: 50_000},
        )

        bid_factors = [0.999, 0.9975, 0.996, 0.994, 0.992, 0.990, 0.987, 0.984][:levels]
        ask_factors = [1.001, 1.0025, 1.004, 1.006, 1.008, 1.010, 1.013, 1.016][:levels]
        tier_quantities = [50, 100, 150, 200, 250, 300, 400, 500][:levels]

        bids_placed = 0
        asks_placed = 0

        # Place bids from market_maker_bid
        for factor, qty in zip(bid_factors, tier_quantities):
            px = round(ref_price * factor, 2)
            if px <= 0:
                continue
            req = OrderCreate(
                trader_id="market_maker_bid",
                symbol=sym,
                side=OrderSide.BUY,
                order_type=OrderType.LIMIT,
                quantity=qty,
                price=px,
            )
            self.place_order(req)
            bids_placed += 1

        # Place asks from market_maker_ask
        for factor, qty in zip(ask_factors, tier_quantities):
            px = round(ref_price * factor, 2)
            if px <= 0:
                continue
            req = OrderCreate(
                trader_id="market_maker_ask",
                symbol=sym,
                side=OrderSide.SELL,
                order_type=OrderType.LIMIT,
                quantity=qty,
                price=px,
            )
            self.place_order(req)
            asks_placed += 1

        best_bid = book.get_best_bid()
        best_ask = book.get_best_ask()
        spread = book.get_spread()

        logger.info(
            "Seeded liquidity for %s: %d bids, %d asks around INR %.2f (Spread: %s).",
            sym, bids_placed, asks_placed, ref_price, str(spread)
        )

        return {
            "symbol": sym,
            "status": "seeded",
            "bids_placed": bids_placed,
            "asks_placed": asks_placed,
            "best_bid": best_bid,
            "best_ask": best_ask,
            "spread": spread,
            "reference_price": ref_price,
        }


# Global singleton instance for application lifespan
trading_service = OrderService()
