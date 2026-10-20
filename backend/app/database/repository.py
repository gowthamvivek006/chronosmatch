"""Database repository for persistent storage of orders, trades, and accounts."""
from typing import List, Optional
from sqlalchemy.orm import Session
from app.database.models import AccountDB, HoldingDB, OrderDB, TradeDB
from app.models.account import Account
from app.models.order import Order
from app.models.trade import Trade


class DatabaseRepository:
    """Repository handling database operations."""

    @staticmethod
    def save_order(db: Session, order: Order) -> OrderDB:
        """Upsert order state to database."""
        db_order = db.query(OrderDB).filter(OrderDB.order_id == order.order_id).first()
        if not db_order:
            db_order = OrderDB(
                order_id=order.order_id,
                trader_id=order.trader_id,
                symbol=order.symbol,
                side=order.side.value,
                order_type=order.order_type.value,
                quantity=order.quantity,
                remaining_quantity=order.remaining_quantity,
                price=order.price,
                timestamp=order.timestamp,
                status=order.status.value,
            )
            db.add(db_order)
        else:
            db_order.remaining_quantity = order.remaining_quantity
            db_order.status = order.status.value

        db.commit()
        db.refresh(db_order)
        return db_order

    @staticmethod
    def save_trade(db: Session, trade: Trade) -> TradeDB:
        """Insert executed trade record into database."""
        db_trade = db.query(TradeDB).filter(TradeDB.trade_id == trade.trade_id).first()
        if db_trade:
            return db_trade
        db_trade = TradeDB(
            trade_id=trade.trade_id,
            symbol=trade.symbol,
            buy_order_id=trade.buy_order_id,
            sell_order_id=trade.sell_order_id,
            buyer_id=trade.buyer_id,
            seller_id=trade.seller_id,
            quantity=trade.quantity,
            execution_price=trade.execution_price,
            total_value=trade.total_value,
            timestamp=trade.timestamp,
            maker_order_id=trade.maker_order_id,
            taker_order_id=trade.taker_order_id,
        )
        db.add(db_trade)
        db.commit()
        db.refresh(db_trade)
        return db_trade

    @staticmethod
    def sync_account(db: Session, account: Account) -> AccountDB:
        """Synchronize in-memory account and holdings to database."""
        db_acc = db.query(AccountDB).filter(AccountDB.account_id == account.account_id).first()
        if not db_acc:
            db_acc = AccountDB(
                account_id=account.account_id,
                cash_balance=account.cash_balance,
                locked_cash=account.locked_cash,
            )
            db.add(db_acc)
        else:
            db_acc.cash_balance = account.cash_balance
            db_acc.locked_cash = account.locked_cash

        # Sync holdings
        db.query(HoldingDB).filter(HoldingDB.account_id == account.account_id).delete()
        for sym, qty in account.holdings.items():
            locked = account.locked_holdings.get(sym, 0)
            db.add(HoldingDB(
                account_id=account.account_id,
                symbol=sym,
                quantity=qty,
                locked_quantity=locked,
            ))

        db.commit()
        db.refresh(db_acc)
        return db_acc

    @staticmethod
    def get_orders(db: Session, symbol: Optional[str] = None, limit: int = 100) -> List[OrderDB]:
        query = db.query(OrderDB)
        if symbol:
            query = query.filter(OrderDB.symbol == symbol.upper().strip())
        return query.order_by(OrderDB.timestamp.desc()).limit(limit).all()

    @staticmethod
    def get_trades(db: Session, symbol: Optional[str] = None, limit: int = 100) -> List[TradeDB]:
        query = db.query(TradeDB)
        if symbol:
            query = query.filter(TradeDB.symbol == symbol.upper().strip())
        return query.order_by(TradeDB.timestamp.desc()).limit(limit).all()
