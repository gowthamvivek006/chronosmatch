"""Unit tests for SQLite database persistence layer."""
from app.database import AccountDB, DatabaseRepository, OrderDB, SessionLocal, TradeDB, init_db
from app.models.account import Account
from app.models.enums import OrderSide, OrderStatus, OrderType
from app.models.order import Order
from app.models.trade import Trade


def test_database_persistence():
    init_db()
    db = SessionLocal()
    try:
        # 1. Order persistence
        order = Order(
            trader_id="db_trader",
            symbol="INFY",
            side=OrderSide.BUY,
            quantity=100,
            price=500.0,
        )
        db_order = DatabaseRepository.save_order(db, order)
        assert db_order.order_id == order.order_id
        assert db_order.quantity == 100
        assert db_order.status == "PENDING"

        # Update order in DB
        order.fill(40)
        updated_db_order = DatabaseRepository.save_order(db, order)
        assert updated_db_order.remaining_quantity == 60
        assert updated_db_order.status == "PARTIALLY_FILLED"

        # 2. Trade persistence
        trade = Trade(
            symbol="INFY",
            buy_order_id=order.order_id,
            sell_order_id="maker_sell_1",
            buyer_id="db_trader",
            seller_id="db_seller",
            quantity=40,
            execution_price=500.0,
        )
        db_trade = DatabaseRepository.save_trade(db, trade)
        assert db_trade.trade_id == trade.trade_id
        assert db_trade.quantity == 40
        assert db_trade.execution_price == 500.0

        # 3. Account synchronization
        acc = Account(account_id="db_trader", cash_balance=80000.0, locked_cash=10000.0)
        acc.deposit_shares("INFY", 40)
        db_acc = DatabaseRepository.sync_account(db, acc)
        assert db_acc.account_id == "db_trader"
        assert db_acc.cash_balance == 80000.0

        # Query back
        orders_list = DatabaseRepository.get_orders(db, symbol="INFY")
        assert len(orders_list) >= 1
        trades_list = DatabaseRepository.get_trades(db, symbol="INFY")
        assert len(trades_list) >= 1
    finally:
        db.close()
