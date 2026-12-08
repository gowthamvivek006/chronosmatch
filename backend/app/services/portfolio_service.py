"""Portfolio and simulated account service."""
import threading
from typing import Dict, List, Optional
from app.core.config import settings
from app.core.exceptions import InsufficientFundsError, InsufficientHoldingsError
from app.core.logging import logger
from app.models.account import Account
from app.models.enums import OrderSide, OrderType
from app.models.order import Order
from app.models.trade import Trade


class PortfolioService:
    """Manages simulated accounts, collateral locking, trade settlement, and portfolio reporting."""

    def __init__(self):
        self._accounts: Dict[str, Account] = {}
        self._lock = threading.RLock()
        
        # Default holdings across all supported symbols for seamless demo experience
        default_shares = {sym: 500 for sym in settings.SUPPORTED_SYMBOLS}
        
        # Seed default demo accounts with generous cash and shares
        self.get_or_create_account("trader_alice", initial_cash=1_000_000.0, initial_holdings=dict(default_shares))
        self.get_or_create_account("trader_bob", initial_cash=1_000_000.0, initial_holdings=dict(default_shares))
        self.get_or_create_account("demo_trader", initial_cash=1_000_000.0, initial_holdings=dict(default_shares))

        # Seed dedicated market maker accounts for liquidity generation
        mm_shares = {sym: 50_000 for sym in settings.SUPPORTED_SYMBOLS}
        self.get_or_create_account("market_maker_bid", initial_cash=100_000_000.0, initial_holdings=dict(mm_shares))
        self.get_or_create_account("market_maker_ask", initial_cash=100_000_000.0, initial_holdings=dict(mm_shares))

    def get_or_create_account(
        self,
        account_id: str,
        initial_cash: float = 500_000.0,
        initial_holdings: Optional[Dict[str, int]] = None
    ) -> Account:
        """Retrieve existing account or initialize a new simulated account with demo assets."""
        aid = account_id.strip()
        with self._lock:
            if aid not in self._accounts:
                acc = Account(account_id=aid, cash_balance=initial_cash)
                if initial_holdings:
                    for sym, qty in initial_holdings.items():
                        acc.deposit_shares(sym, qty)
                self._accounts[aid] = acc
                logger.info("Initialized simulated account '%s' with INR %.2f cash.", aid, initial_cash)
            return self._accounts[aid]

    def get_account(self, account_id: str) -> Optional[Account]:
        """Look up account by ID."""
        with self._lock:
            return self._accounts.get(account_id.strip())

    def validate_and_reserve(self, order: Order, estimated_market_price: Optional[float] = None) -> None:
        """Verify account balances and reserve funds or shares before accepting order into engine."""
        with self._lock:
            acc = self.get_or_create_account(order.trader_id)

            if order.side == OrderSide.BUY:
                if order.order_type == OrderType.LIMIT and order.price is not None:
                    required_cash = order.quantity * order.price
                else:
                    # For market orders, reserve based on reference price or default
                    price = estimated_market_price if (estimated_market_price and estimated_market_price > 0) else 500.0
                    required_cash = order.quantity * price
                
                acc.lock_cash(required_cash)
            else:
                # SELL: reserve asset shares
                acc.lock_holding(order.symbol, order.quantity)

    def release_reservation(self, order: Order, unit_price: Optional[float] = None) -> None:
        """Release remaining locked collateral when an order is cancelled or expires."""
        with self._lock:
            acc = self.get_account(order.trader_id)
            if not acc or order.remaining_quantity <= 0:
                return

            if order.side == OrderSide.BUY:
                px = order.price if order.price is not None else (unit_price if unit_price else 500.0)
                refund = order.remaining_quantity * px
                acc.unlock_cash(refund)
            else:
                acc.unlock_holding(order.symbol, order.remaining_quantity)

    def settle_trade(self, trade: Trade, buy_order: Order, sell_order: Order) -> None:
        """Settle executed trade between buyer and seller accounts."""
        with self._lock:
            buyer = self.get_or_create_account(trade.buyer_id)
            seller = self.get_or_create_account(trade.seller_id)

            reserved_price = buy_order.price if buy_order.price else trade.execution_price
            buyer.execute_buy(trade.symbol, trade.quantity, trade.execution_price, reserved_price)
            seller.execute_sell(trade.symbol, trade.quantity, trade.execution_price)

            logger.info(
                "Settled trade %s: %d %s @ INR %.2f between %s and %s.",
                trade.trade_id, trade.quantity, trade.symbol, trade.execution_price,
                trade.buyer_id, trade.seller_id
            )

    def get_portfolio_summary(self, account_id: str, current_prices: Optional[Dict[str, float]] = None) -> dict:
        """Generate comprehensive portfolio report including positions and valuations."""
        prices = current_prices or {}
        with self._lock:
            acc = self.get_or_create_account(account_id)
            positions = []
            total_holdings_value = 0.0

            from app.core.companies import get_reference_price
            for sym in settings.SUPPORTED_SYMBOLS:
                qty = acc.holdings.get(sym, 0)
                locked = acc.locked_holdings.get(sym, 0)
                avail = max(0, qty - locked)
                px = prices.get(sym) or get_reference_price(sym)
                mkt_val = round(qty * px, 2)
                total_holdings_value += mkt_val

                positions.append({
                    "symbol": sym,
                    "quantity": qty,
                    "locked_quantity": locked,
                    "available_quantity": avail,
                    "last_price": px if px > 0 else None,
                    "market_value": mkt_val,
                })

            total_portfolio_value = round(acc.cash_balance + total_holdings_value, 2)

            return {
                "account_id": acc.account_id,
                "cash_balance": acc.cash_balance,
                "locked_cash": acc.locked_cash,
                "available_cash": acc.available_cash,
                "total_market_value": total_portfolio_value,
                "positions": positions,
            }
