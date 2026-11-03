"""Unit tests for the price-time priority Matching Engine."""
import pytest
from app.matching import MatchingEngine
from app.models import Order, OrderSide, OrderStatus, OrderType


@pytest.fixture
def engine():
    """Provides a fresh MatchingEngine instance for each test."""
    eng = MatchingEngine()
    eng.reset()
    return eng


class TestMatchingEngineCore:
    """Test suite for price-time priority matching mechanics."""

    def test_no_match_scenario(self, engine: MatchingEngine):
        """Buy price < Sell price -> orders rest in book, 0 trades."""
        sell_order = Order(
            trader_id="seller", symbol="INFY", side=OrderSide.SELL,
            order_type=OrderType.LIMIT, quantity=100, price=505.0
        )
        res_sell = engine.process_order(sell_order)
        assert res_sell.trade_count == 0
        assert sell_order.status == OrderStatus.PENDING

        buy_order = Order(
            trader_id="buyer", symbol="INFY", side=OrderSide.BUY,
            order_type=OrderType.LIMIT, quantity=50, price=500.0
        )
        res_buy = engine.process_order(buy_order)
        assert res_buy.trade_count == 0
        assert buy_order.status == OrderStatus.PENDING

        book = engine.get_or_create_book("INFY")
        assert book.get_best_bid() == 500.0
        assert book.get_best_ask() == 505.0
        assert book.get_spread() == 5.0

    def test_exact_limit_match(self, engine: MatchingEngine):
        """BUY 100 @ 500 matches SELL 100 @ 500 exactly."""
        sell = Order(trader_id="s1", symbol="INFY", side=OrderSide.SELL, quantity=100, price=500.0)
        engine.process_order(sell)

        buy = Order(trader_id="b1", symbol="INFY", side=OrderSide.BUY, quantity=100, price=500.0)
        res = engine.process_order(buy)

        assert res.trade_count == 1
        assert res.filled_quantity == 100
        assert res.is_fully_filled is True
        assert buy.status == OrderStatus.FILLED
        assert sell.status == OrderStatus.FILLED

        trade = res.trades[0]
        assert trade.quantity == 100
        assert trade.execution_price == 500.0
        assert trade.buyer_id == "b1"
        assert trade.seller_id == "s1"
        assert trade.maker_order_id == sell.order_id
        assert trade.taker_order_id == buy.order_id

        book = engine.get_or_create_book("INFY")
        assert book.is_empty is True

    def test_partial_fill_taker_rests_remaining(self, engine: MatchingEngine):
        """Resting SELL 60 @ 500. Incoming BUY 100 @ 500 -> 60 traded, BUY 40 rests on book."""
        sell = Order(trader_id="s1", symbol="INFY", side=OrderSide.SELL, quantity=60, price=500.0)
        engine.process_order(sell)

        buy = Order(trader_id="b1", symbol="INFY", side=OrderSide.BUY, quantity=100, price=500.0)
        res = engine.process_order(buy)

        assert res.trade_count == 1
        assert res.trades[0].quantity == 60
        assert res.filled_quantity == 60
        assert res.remaining_quantity == 40
        assert buy.status == OrderStatus.PARTIALLY_FILLED
        assert sell.status == OrderStatus.FILLED

        book = engine.get_or_create_book("INFY")
        assert book.get_best_bid() == 500.0
        assert book.total_bid_volume == 40
        assert book.get_best_ask() is None

    def test_execution_price_determined_by_resting_maker(self, engine: MatchingEngine):
        """Resting SELL maker @ 500. Aggressive BUY @ 510 -> executed @ 500 (maker price)."""
        sell = Order(trader_id="maker", symbol="INFY", side=OrderSide.SELL, quantity=50, price=500.0)
        engine.process_order(sell)

        buy = Order(trader_id="taker", symbol="INFY", side=OrderSide.BUY, quantity=50, price=510.0)
        res = engine.process_order(buy)

        assert res.trade_count == 1
        assert res.trades[0].execution_price == 500.0

    def test_price_priority_lowest_ask_matched_first(self, engine: MatchingEngine):
        """Two resting asks: 505 and 500. Incoming BUY @ 510 must match 500 first."""
        s1 = Order(trader_id="s_expensive", symbol="INFY", side=OrderSide.SELL, quantity=50, price=505.0)
        s2 = Order(trader_id="s_cheap", symbol="INFY", side=OrderSide.SELL, quantity=50, price=500.0)
        engine.process_order(s1)
        engine.process_order(s2)

        buy = Order(trader_id="b1", symbol="INFY", side=OrderSide.BUY, quantity=60, price=510.0)
        res = engine.process_order(buy)

        assert res.trade_count == 2
        # First trade matched with s2 at 500 for 50 units
        assert res.trades[0].execution_price == 500.0
        assert res.trades[0].quantity == 50
        assert res.trades[0].seller_id == "s_cheap"
        # Second trade matched with s1 at 505 for 10 units
        assert res.trades[1].execution_price == 505.0
        assert res.trades[1].quantity == 10
        assert res.trades[1].seller_id == "s_expensive"

        assert buy.is_filled is True
        assert s2.is_filled is True
        assert s1.remaining_quantity == 40

    def test_time_priority_fifo_tie_breaking(self, engine: MatchingEngine):
        """Two resting asks at same price (500). Earlier order matched first."""
        s_first = Order(trader_id="first", symbol="INFY", side=OrderSide.SELL, quantity=30, price=500.0)
        s_second = Order(trader_id="second", symbol="INFY", side=OrderSide.SELL, quantity=30, price=500.0)
        engine.process_order(s_first)
        engine.process_order(s_second)

        buy = Order(trader_id="buyer", symbol="INFY", side=OrderSide.BUY, quantity=40, price=500.0)
        res = engine.process_order(buy)

        assert res.trade_count == 2
        # Trade 1: All 30 of s_first
        assert res.trades[0].seller_id == "first"
        assert res.trades[0].quantity == 30
        assert s_first.is_filled is True
        # Trade 2: 10 of s_second
        assert res.trades[1].seller_id == "second"
        assert res.trades[1].quantity == 10
        assert s_second.remaining_quantity == 20

    def test_sweep_multiple_price_levels(self, engine: MatchingEngine):
        """Single BUY sweeps across 3 ask price levels."""
        engine.process_order(Order(trader_id="s1", symbol="INFY", side=OrderSide.SELL, quantity=50, price=100.0))
        engine.process_order(Order(trader_id="s2", symbol="INFY", side=OrderSide.SELL, quantity=50, price=101.0))
        engine.process_order(Order(trader_id="s3", symbol="INFY", side=OrderSide.SELL, quantity=50, price=102.0))

        buy = Order(trader_id="b_sweeper", symbol="INFY", side=OrderSide.BUY, quantity=120, price=105.0)
        res = engine.process_order(buy)

        assert res.trade_count == 3
        assert res.trades[0].quantity == 50
        assert res.trades[0].execution_price == 100.0
        assert res.trades[1].quantity == 50
        assert res.trades[1].execution_price == 101.0
        assert res.trades[2].quantity == 20
        assert res.trades[2].execution_price == 102.0
        assert buy.is_filled is True

        book = engine.get_or_create_book("INFY")
        assert book.get_best_ask() == 102.0
        assert book.total_ask_volume == 30

    def test_market_buy_order_execution(self, engine: MatchingEngine):
        """Market BUY takes best ask without price limit."""
        engine.process_order(Order(trader_id="s1", symbol="INFY", side=OrderSide.SELL, quantity=50, price=500.0))
        engine.process_order(Order(trader_id="s2", symbol="INFY", side=OrderSide.SELL, quantity=50, price=502.0))

        market_buy = Order(
            trader_id="m_buyer", symbol="INFY", side=OrderSide.BUY,
            order_type=OrderType.MARKET, quantity=80
        )
        res = engine.process_order(market_buy)

        assert res.trade_count == 2
        assert res.filled_quantity == 80
        assert res.is_fully_filled is True
        assert res.trades[0].execution_price == 500.0
        assert res.trades[0].quantity == 50
        assert res.trades[1].execution_price == 502.0
        assert res.trades[1].quantity == 30

    def test_market_order_liquidity_exhaustion(self, engine: MatchingEngine):
        """Market BUY for 100 when only 40 available: 40 filled, 60 unfilled, does NOT rest on book."""
        engine.process_order(Order(trader_id="s1", symbol="INFY", side=OrderSide.SELL, quantity=40, price=500.0))

        market_buy = Order(
            trader_id="m_buyer", symbol="INFY", side=OrderSide.BUY,
            order_type=OrderType.MARKET, quantity=100
        )
        res = engine.process_order(market_buy)

        assert res.trade_count == 1
        assert res.filled_quantity == 40
        assert res.remaining_quantity == 60
        assert market_buy.status == OrderStatus.PARTIALLY_FILLED

        # Crucial: Unfilled market order remainder must NEVER enter the resting book!
        book = engine.get_or_create_book("INFY")
        assert book.is_empty is True
        assert book.total_bid_volume == 0

    def test_market_order_zero_liquidity_cancelled(self, engine: MatchingEngine):
        """Market BUY with empty book must transition to CANCELLED instead of staying PENDING."""
        market_buy = Order(
            trader_id="m_buyer", symbol="INFY", side=OrderSide.BUY,
            order_type=OrderType.MARKET, quantity=50
        )
        res = engine.process_order(market_buy)
        assert res.trade_count == 0
        assert res.filled_quantity == 0
        assert market_buy.status == OrderStatus.CANCELLED
        book = engine.get_or_create_book("INFY")
        assert book.is_empty is True

    def test_market_summary_and_trade_lookups(self, engine: MatchingEngine):
        """Test telemetry, market depth summary, and trade indexing."""
        engine.process_order(Order(trader_id="s1", symbol="INFY", side=OrderSide.SELL, quantity=50, price=500.0))
        buy = Order(trader_id="b1", symbol="INFY", side=OrderSide.BUY, quantity=50, price=500.0)
        engine.process_order(buy)

        summary = engine.get_market_summary("INFY")
        assert summary["symbol"] == "INFY"
        assert summary["last_price"] == 500.0
        assert summary["total_volume"] == 50

        trades = engine.get_trades("INFY")
        assert len(trades) == 1
        trade = trades[0]

        # Look up by ID
        found = engine.get_trade_by_id(trade.trade_id)
        assert found == trade

        # Look up by Order ID
        order_trades = engine.get_trades_for_order(buy.order_id)
        assert len(order_trades) == 1
        assert order_trades[0] == trade

        # Telemetry
        tele = engine.telemetry
        assert tele["orders_processed"] == 2
        assert tele["trades_generated"] == 1
        assert tele["avg_matching_latency_ns"] > 0
