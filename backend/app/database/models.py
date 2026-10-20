"""SQLAlchemy ORM models for persistent storage."""
import time
from sqlalchemy import Column, Float, Integer, String
from app.database.connection import Base


class AccountDB(Base):
    __tablename__ = "accounts"

    account_id = Column(String(50), primary_key=True, index=True)
    cash_balance = Column(Float, default=100000.0)
    locked_cash = Column(Float, default=0.0)
    created_at = Column(Float, default=time.time)


class HoldingDB(Base):
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(String(50), index=True)
    symbol = Column(String(15), index=True)
    quantity = Column(Integer, default=0)
    locked_quantity = Column(Integer, default=0)


class OrderDB(Base):
    __tablename__ = "orders"

    order_id = Column(String(64), primary_key=True, index=True)
    trader_id = Column(String(50), index=True)
    symbol = Column(String(15), index=True)
    side = Column(String(10), nullable=False)
    order_type = Column(String(10), nullable=False)
    quantity = Column(Integer, nullable=False)
    remaining_quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=True)
    timestamp = Column(Float, nullable=False)
    status = Column(String(20), nullable=False)


class TradeDB(Base):
    __tablename__ = "trades"

    trade_id = Column(String(64), primary_key=True, index=True)
    symbol = Column(String(15), index=True)
    buy_order_id = Column(String(64), index=True)
    sell_order_id = Column(String(64), index=True)
    buyer_id = Column(String(50), index=True)
    seller_id = Column(String(50), index=True)
    quantity = Column(Integer, nullable=False)
    execution_price = Column(Float, nullable=False)
    total_value = Column(Float, nullable=False)
    timestamp = Column(Float, nullable=False)
    maker_order_id = Column(String(64), nullable=True)
    taker_order_id = Column(String(64), nullable=True)
