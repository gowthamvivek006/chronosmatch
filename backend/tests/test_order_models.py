"""Unit tests for Order domain model, enums, lifecycle methods, and Pydantic schemas."""
import pytest
from pydantic import ValidationError

from app.core.exceptions import InvalidOrderStateError, OrderValidationError
from app.models import Order, OrderSide, OrderStatus, OrderType
from app.schemas import OrderCreate, OrderResponse


class TestOrderDomainModel:
    """Test suite for domain Order dataclass and lifecycle rules."""

    def test_create_valid_limit_buy_order(self):
        order = Order(
            trader_id="trader_1",
            symbol="INFY",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=500.0,
        )
        assert order.trader_id == "trader_1"
        assert order.symbol == "INFY"
        assert order.side == OrderSide.BUY
        assert order.order_type == OrderType.LIMIT
        assert order.quantity == 100
        assert order.remaining_quantity == 100
        assert order.filled_quantity == 0
        assert order.price == 500.0
        assert order.status == OrderStatus.PENDING
        assert order.is_active is True
        assert order.is_filled is False
        assert order.sequence > 0

    def test_create_valid_market_order(self):
        order = Order(
            trader_id="trader_2",
            symbol="TCS",
            side=OrderSide.SELL,
            order_type=OrderType.MARKET,
            quantity=50,
            price=None,
        )
        assert order.order_type == OrderType.MARKET
        assert order.price is None
        assert order.remaining_quantity == 50
        assert order.is_active is True

    def test_string_case_normalization(self):
        order = Order(
            trader_id="  trader_3  ",
            symbol="reliance ",
            side="buy",  # type: ignore
            order_type="limit",  # type: ignore
            quantity=25,
            price=2500.0,
        )
        assert order.trader_id == "trader_3"
        assert order.symbol == "RELIANCE"
        assert order.side == OrderSide.BUY
        assert order.order_type == OrderType.LIMIT

    def test_zero_or_negative_quantity_raises(self):
        with pytest.raises(OrderValidationError, match="quantity must be strictly positive"):
            Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=0, price=100.0)

        with pytest.raises(OrderValidationError, match="quantity must be strictly positive"):
            Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=-5, price=100.0)

    def test_limit_order_without_positive_price_raises(self):
        with pytest.raises(OrderValidationError, match="LIMIT orders require price > 0"):
            Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, order_type=OrderType.LIMIT, quantity=10, price=None)

        with pytest.raises(OrderValidationError, match="LIMIT orders require price > 0"):
            Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, order_type=OrderType.LIMIT, quantity=10, price=0.0)

        with pytest.raises(OrderValidationError, match="LIMIT orders require price > 0"):
            Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, order_type=OrderType.LIMIT, quantity=10, price=-10.0)

    def test_missing_trader_id_or_symbol_raises(self):
        with pytest.raises(OrderValidationError, match="trader_id must be a non-empty string"):
            Order(trader_id="", symbol="INFY", side=OrderSide.BUY, quantity=10, price=100.0)

        with pytest.raises(OrderValidationError, match="symbol must be specified"):
            Order(trader_id="t1", symbol="", side=OrderSide.BUY, quantity=10, price=100.0)

    def test_partial_fill_and_full_fill_lifecycle(self):
        order = Order(
            trader_id="t1",
            symbol="INFY",
            side=OrderSide.BUY,
            quantity=100,
            price=500.0,
        )
        assert order.status == OrderStatus.PENDING

        # Execute partial fill of 40 units
        remaining = order.fill(40)
        assert remaining == 60
        assert order.remaining_quantity == 60
        assert order.filled_quantity == 40
        assert order.status == OrderStatus.PARTIALLY_FILLED
        assert order.is_active is True
        assert order.is_filled is False

        # Execute remaining 60 units
        remaining = order.fill(60)
        assert remaining == 0
        assert order.remaining_quantity == 0
        assert order.filled_quantity == 100
        assert order.status == OrderStatus.FILLED
        assert order.is_active is False
        assert order.is_filled is True

    def test_fill_more_than_remaining_raises(self):
        order = Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=50, price=100.0)
        with pytest.raises(OrderValidationError, match="Cannot fill 60 units; only 50 units remaining"):
            order.fill(60)

    def test_fill_already_filled_order_raises(self):
        order = Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=50, price=100.0)
        order.fill(50)
        with pytest.raises(InvalidOrderStateError, match="Cannot fill order .* in inactive status 'FILLED'"):
            order.fill(10)

    def test_cancellation_rules(self):
        order = Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=100, price=500.0)
        order.fill(30)
        assert order.status == OrderStatus.PARTIALLY_FILLED

        # Partially filled order CAN be cancelled
        order.cancel()
        assert order.status == OrderStatus.CANCELLED
        assert order.is_active is False
        assert order.remaining_quantity == 70

        # Cannot cancel an already cancelled order
        with pytest.raises(InvalidOrderStateError, match="already cancelled"):
            order.cancel()

        # Cannot cancel a completely filled order
        filled_order = Order(trader_id="t2", symbol="INFY", side=OrderSide.SELL, quantity=20, price=500.0)
        filled_order.fill(20)
        with pytest.raises(InvalidOrderStateError, match="Cannot cancel completely filled order"):
            filled_order.cancel()

    def test_reject_rules(self):
        order = Order(trader_id="t1", symbol="INFY", side=OrderSide.BUY, quantity=10, price=100.0)
        order.reject("Risk limit exceeded")
        assert order.status == OrderStatus.REJECTED

        # Cannot reject non-pending order
        with pytest.raises(InvalidOrderStateError, match="Cannot reject order"):
            order.reject()

    def test_to_dict_serialization(self):
        order = Order(
            trader_id="t_acc",
            symbol="INFY",
            side=OrderSide.BUY,
            quantity=10,
            price=250.0,
        )
        d = order.to_dict()
        assert d["trader_id"] == "t_acc"
        assert d["symbol"] == "INFY"
        assert d["side"] == "BUY"
        assert d["quantity"] == 10
        assert d["remaining_quantity"] == 10
        assert d["filled_quantity"] == 0
        assert d["price"] == 250.0
        assert d["status"] == "PENDING"


class TestOrderPydanticSchemas:
    """Test suite for API request/response validation schemas."""

    def test_valid_order_create_limit(self):
        schema = OrderCreate(
            trader_id="trader_alice",
            symbol="infy",
            side=OrderSide.BUY,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=450.5,
        )
        assert schema.symbol == "INFY"
        assert schema.price == 450.5
        assert schema.quantity == 50

    def test_valid_order_create_market(self):
        schema = OrderCreate(
            trader_id="trader_bob",
            symbol="TCS",
            side=OrderSide.SELL,
            order_type=OrderType.MARKET,
            quantity=10,
        )
        assert schema.symbol == "TCS"
        assert schema.price is None
        assert schema.order_type == OrderType.MARKET

    def test_schema_rejects_limit_order_missing_price(self):
        with pytest.raises(ValidationError, match="LIMIT orders require a price strictly greater than 0"):
            OrderCreate(
                trader_id="t1",
                symbol="INFY",
                side=OrderSide.BUY,
                order_type=OrderType.LIMIT,
                quantity=10,
                price=None,
            )

    def test_schema_rejects_negative_price(self):
        with pytest.raises(ValidationError, match="LIMIT orders require a price strictly greater than 0"):
            OrderCreate(
                trader_id="t1",
                symbol="INFY",
                side=OrderSide.BUY,
                order_type=OrderType.LIMIT,
                quantity=10,
                price=-10.0,
            )

    def test_schema_rejects_zero_or_negative_quantity(self):
        with pytest.raises(ValidationError):
            OrderCreate(
                trader_id="t1",
                symbol="INFY",
                side=OrderSide.BUY,
                quantity=0,
                price=100.0,
            )

    def test_schema_rejects_blank_trader_id(self):
        with pytest.raises(ValidationError):
            OrderCreate(
                trader_id="   ",
                symbol="INFY",
                side=OrderSide.BUY,
                quantity=10,
                price=100.0,
            )

    def test_schema_rejects_invalid_symbol_symbols(self):
        with pytest.raises(ValidationError, match="symbol must contain only alphanumeric characters"):
            OrderCreate(
                trader_id="t1",
                symbol="INFY$#",
                side=OrderSide.BUY,
                quantity=10,
                price=100.0,
            )

    def test_order_response_model(self):
        order = Order(
            trader_id="trader_xyz",
            symbol="RELIANCE",
            side=OrderSide.BUY,
            quantity=100,
            price=2400.0,
        )
        response = OrderResponse.model_validate(order)
        assert response.order_id == order.order_id
        assert response.trader_id == "trader_xyz"
        assert response.symbol == "RELIANCE"
        assert response.quantity == 100
        assert response.remaining_quantity == 100
        assert response.filled_quantity == 0
        assert response.price == 2400.0
        assert response.status == OrderStatus.PENDING
