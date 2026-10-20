"""Unit tests for Account, PortfolioService, and collateral locking."""
import pytest
from app.core.exceptions import InsufficientFundsError, InsufficientHoldingsError
from app.models.account import Account
from app.models.enums import OrderSide, OrderType
from app.models.order import Order
from app.models.trade import Trade
from app.services.portfolio_service import PortfolioService


class TestPortfolioService:
    """Test suite for balance management and collateral locking."""

    def test_account_creation_and_balance(self):
        service = PortfolioService()
        acc = service.get_or_create_account("trader_new", initial_cash=50_000.0)
        assert acc.account_id == "trader_new"
        assert acc.cash_balance == 50_000.0
        assert acc.locked_cash == 0.0
        assert acc.available_cash == 50_000.0

    def test_insufficient_funds_rejected(self):
        service = PortfolioService()
        service.get_or_create_account("trader_poor", initial_cash=100.0)
        order = Order(
            trader_id="trader_poor", symbol="INFY", side=OrderSide.BUY,
            quantity=10, price=500.0  # Requires 5000.0
        )
        with pytest.raises(InsufficientFundsError, match="insufficient cash"):
            service.validate_and_reserve(order)

    def test_insufficient_holdings_rejected(self):
        service = PortfolioService()
        service.get_or_create_account("trader_empty", initial_cash=10_000.0)
        order = Order(
            trader_id="trader_empty", symbol="INFY", side=OrderSide.SELL,
            quantity=10, price=500.0
        )
        with pytest.raises(InsufficientHoldingsError, match="insufficient INFY shares"):
            service.validate_and_reserve(order)

    def test_collateral_reservation_and_release_on_cancel(self):
        service = PortfolioService()
        acc = service.get_or_create_account("trader_lock", initial_cash=10_000.0)
        order = Order(
            trader_id="trader_lock", symbol="INFY", side=OrderSide.BUY,
            quantity=10, price=500.0  # 5,000 cash locked
        )
        service.validate_and_reserve(order)
        assert acc.locked_cash == 5_000.0
        assert acc.available_cash == 5_000.0

        # Cancel order releases reservation
        service.release_reservation(order)
        assert acc.locked_cash == 0.0
        assert acc.available_cash == 10_000.0

    def test_trade_settlement_updates_balances(self):
        service = PortfolioService()
        buyer = service.get_or_create_account("buyer_1", initial_cash=100_000.0)
        seller = service.get_or_create_account("seller_1", initial_cash=50_000.0, initial_holdings={"INFY": 20})

        buy_order = Order(trader_id="buyer_1", symbol="INFY", side=OrderSide.BUY, quantity=10, price=500.0)
        sell_order = Order(trader_id="seller_1", symbol="INFY", side=OrderSide.SELL, quantity=10, price=500.0)

        service.validate_and_reserve(buy_order)
        service.validate_and_reserve(sell_order)

        trade = Trade(
            symbol="INFY",
            buy_order_id=buy_order.order_id,
            sell_order_id=sell_order.order_id,
            buyer_id="buyer_1",
            seller_id="seller_1",
            quantity=10,
            execution_price=500.0,
        )

        service.settle_trade(trade, buy_order, sell_order)

        # Buyer: cash = 100,000 - 5,000 = 95,000, holdings = 10
        assert buyer.cash_balance == 95_000.0
        assert buyer.locked_cash == 0.0
        assert buyer.holdings["INFY"] == 10

        # Seller: cash = 50,000 + 5,000 = 55,000, holdings = 10
        assert seller.cash_balance == 55_000.0
        assert seller.holdings["INFY"] == 10
        assert seller.locked_holdings["INFY"] == 0
