"""Unit tests for PriceLevel and OrderBook components."""
import pytest
from app.core.exceptions import OrderNotFoundError, OrderValidationError
from app.matching import OrderBook, PriceLevel
from app.models import Order, OrderSide, OrderStatus, OrderType


class TestPriceLevel:
    """Test suite for single price level FIFO queue and aggregation."""

    def test_price_level_add_and_fifo_order(self):
        level = PriceLevel(price=100.0)
        assert level.is_empty is True
        assert level.total_volume == 0

        o1 = Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=50, price=100.0)
        o2 = Order(trader_id="t2", symbol="INFY", side=OrderSide.BUY, quantity=30, price=100.0)

        level.add_order(o1)
        level.add_order(o2)

        assert level.is_empty is False
        assert level.order_count == 2
        assert level.total_volume == 80

        # FIFO inspection
        assert level.peek_front() == o1
        popped = level.pop_front()
        assert popped == o1
        assert level.order_count == 1
        assert level.total_volume == 30
        assert level.peek_front() == o2

    def test_price_level_remove_order(self):
        level = PriceLevel(price=200.0)
        o1 = Order(trader_id="t1", symbol="INFY", side=OrderSide.SELL, quantity=10, price=200.0)
        o2 = Order(trader_id="t2", symbol="INFY", side=OrderSide.SELL, quantity=25, price=200.0)

        level.add_order(o1)
        level.add_order(o2)

        removed = level.remove_order(o1)
        assert removed is True
        assert level.order_count == 1
        assert level.total_volume == 25
        assert level.peek_front() == o2


class TestOrderBook:
    """Test suite for in-memory limit OrderBook."""

    def test_empty_book_state(self):
        book = OrderBook(symbol="INFY")
        assert book.symbol == "INFY"
        assert book.get_best_bid() is None
        assert book.get_best_ask() is None
        assert book.get_spread() is None
        assert book.total_bid_volume == 0
        assert book.total_ask_volume == 0
        assert book.order_count == 0
        assert book.is_empty is True

    def test_add_bids_and_best_bid(self):
        book = OrderBook(symbol="INFY")
        o1 = Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=100, price=500.0)
        o2 = Order(trader_id="t2", symbol="INFY", side=OrderSide.BUY, quantity=50, price=505.0)
        o3 = Order(trader_id="t3", symbol="INFY", side=OrderSide.BUY, quantity=25, price=495.0)

        book.add_order(o1)
        book.add_order(o2)
        book.add_order(o3)

        assert book.get_best_bid() == 505.0  # highest bid
        assert book.total_bid_volume == 175
        assert book.order_count == 3

    def test_add_asks_and_best_ask(self):
        book = OrderBook(symbol="INFY")
        o1 = Order(trader_id="t1", symbol="INFY", side=OrderSide.SELL, quantity=40, price=510.0)
        o2 = Order(trader_id="t2", symbol="INFY", side=OrderSide.SELL, quantity=60, price=508.0)
        o3 = Order(trader_id="t3", symbol="INFY", side=OrderSide.SELL, quantity=80, price=515.0)

        book.add_order(o1)
        book.add_order(o2)
        book.add_order(o3)

        assert book.get_best_ask() == 508.0  # lowest ask
        assert book.total_ask_volume == 180
        assert book.order_count == 3

    def test_spread_calculation(self):
        book = OrderBook(symbol="INFY")
        book.add_order(Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=50, price=500.0))
        book.add_order(Order(trader_id="t2", symbol="INFY", side=OrderSide.SELL, quantity=50, price=505.5))

        assert book.get_best_bid() == 500.0
        assert book.get_best_ask() == 505.5
        assert book.get_spread() == 5.5

    def test_fifo_priority_at_same_price(self):
        book = OrderBook(symbol="INFY")
        o1 = Order(trader_id="alice", symbol="INFY", side=OrderSide.BUY, quantity=10, price=500.0)
        o2 = Order(trader_id="bob", symbol="INFY", side=OrderSide.BUY, quantity=20, price=500.0)

        book.add_order(o1)
        book.add_order(o2)

        orders_at_500 = book.get_orders_at_price(OrderSide.BUY, 500.0)
        assert len(orders_at_500) == 2
        assert orders_at_500[0].order_id == o1.order_id
        assert orders_at_500[1].order_id == o2.order_id

    def test_depth_aggregation(self):
        book = OrderBook(symbol="INFY")
        # Add bids
        book.add_order(Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=100, price=500.0))
        book.add_order(Order(trader_id="t2", symbol="INFY", side=OrderSide.BUY, quantity=50, price=500.0))
        book.add_order(Order(trader_id="t3", symbol="INFY", side=OrderSide.BUY, quantity=200, price=498.0))
        # Add asks
        book.add_order(Order(trader_id="t4", symbol="INFY", side=OrderSide.SELL, quantity=75, price=502.0))
        book.add_order(Order(trader_id="t5", symbol="INFY", side=OrderSide.SELL, quantity=85, price=505.0))

        depth = book.get_depth(levels=5)
        assert depth["symbol"] == "INFY"
        assert depth["best_bid"] == 500.0
        assert depth["best_ask"] == 502.0
        assert depth["spread"] == 2.0

        # Verify Bids sorted descending
        bids = depth["bids"]
        assert len(bids) == 2
        assert bids[0]["price"] == 500.0
        assert bids[0]["quantity"] == 150  # 100 + 50
        assert bids[0]["order_count"] == 2
        assert bids[1]["price"] == 498.0
        assert bids[1]["quantity"] == 200

        # Verify Asks sorted ascending
        asks = depth["asks"]
        assert len(asks) == 2
        assert asks[0]["price"] == 502.0
        assert asks[0]["quantity"] == 75
        assert asks[1]["price"] == 505.0
        assert asks[1]["quantity"] == 85

    def test_cancel_order(self):
        book = OrderBook(symbol="INFY")
        o1 = Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=100, price=500.0)
        book.add_order(o1)

        assert book.order_count == 1
        assert book.total_bid_volume == 100

        cancelled = book.cancel_order(o1.order_id)
        assert cancelled.order_id == o1.order_id
        assert cancelled.status == OrderStatus.CANCELLED
        assert book.order_count == 0
        assert book.total_bid_volume == 0
        assert book.get_best_bid() is None

    def test_cancel_non_existent_order_raises(self):
        book = OrderBook(symbol="INFY")
        with pytest.raises(OrderNotFoundError):
            book.cancel_order("non_existent_id")

    def test_reject_symbol_mismatch(self):
        book = OrderBook(symbol="INFY")
        order = Order(trader_id="t1", symbol="TCS", side=OrderSide.BUY, quantity=10, price=100.0)
        with pytest.raises(OrderValidationError, match="does not match book symbol"):
            book.add_order(order)

    def test_reject_market_order_in_resting_book(self):
        book = OrderBook(symbol="INFY")
        order = Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, order_type=OrderType.MARKET, quantity=10)
        with pytest.raises(OrderValidationError, match="Only LIMIT orders"):
            book.add_order(order)

    def test_reject_duplicate_order_id(self):
        book = OrderBook(symbol="INFY")
        order = Order(order_id="dup_1", trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=10, price=100.0)
        book.add_order(order)
        with pytest.raises(OrderValidationError, match="already exists"):
            book.add_order(order)

    def test_clear_order_book(self):
        book = OrderBook(symbol="INFY")
        book.add_order(Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=10, price=100.0))
        book.add_order(Order(trader_id="t2", symbol="INFY", side=OrderSide.SELL, quantity=20, price=110.0))
        assert book.order_count == 2
        book.clear()
        assert book.order_count == 0
        assert book.is_empty is True
        assert book.get_best_bid() is None
        assert book.get_best_ask() is None
