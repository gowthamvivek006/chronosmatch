"""Integration tests for FastAPI REST endpoints."""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


class TestRestAPI:
    """Comprehensive test suite for REST API endpoints."""

    def test_health_telemetry_endpoint(self):
        res = client.get("/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "healthy"
        assert "telemetry" in data

    def test_create_account_and_query_portfolio(self):
        acc_payload = {
            "account_id": "api_trader_1",
            "initial_cash": 150000.0,
            "initial_holdings": {"INFY": 50}
        }
        res = client.post("/accounts", json=acc_payload)
        assert res.status_code == 201
        data = res.json()
        assert data["account_id"] == "api_trader_1"
        assert data["cash_balance"] == 150000.0

        # Query portfolio
        port_res = client.get("/portfolio/api_trader_1")
        assert port_res.status_code == 200
        port_data = port_res.json()
        assert port_data["account_id"] == "api_trader_1"
        assert any(p["symbol"] == "INFY" for p in port_data["positions"])

    def test_place_order_and_fetch_book(self):
        # Place LIMIT BUY
        buy_payload = {
            "trader_id": "api_trader_1",
            "symbol": "INFY",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 20,
            "price": 490.0,
        }
        res_buy = client.post("/orders", json=buy_payload)
        assert res_buy.status_code == 201
        buy_data = res_buy.json()
        order_id = buy_data["order_id"]
        assert buy_data["status"] == "PENDING"

        # Check orderbook
        book_res = client.get("/orderbook/INFY")
        assert book_res.status_code == 200
        book_data = book_res.json()
        assert book_data["best_bid"] == 490.0

        # Query order by ID
        order_res = client.get(f"/orders/{order_id}")
        assert order_res.status_code == 200
        assert order_res.json()["order_id"] == order_id

        # Cancel order
        cancel_res = client.delete(f"/orders/{order_id}")
        assert cancel_res.status_code == 200
        assert cancel_res.json()["status"] == "CANCELLED"

    def test_order_match_and_trades_api(self):
        # Create seller with shares
        client.post("/accounts", json={
            "account_id": "api_seller",
            "initial_cash": 10000.0,
            "initial_holdings": {"TCS": 100}
        })
        # Create buyer with adequate cash (50 * 3200 = 160,000)
        client.post("/accounts", json={
            "account_id": "api_buyer",
            "initial_cash": 200000.0,
        })

        # Place resting SELL
        client.post("/orders", json={
            "trader_id": "api_seller",
            "symbol": "TCS",
            "side": "SELL",
            "order_type": "LIMIT",
            "quantity": 50,
            "price": 3200.0,
        })

        # Place matching BUY
        res = client.post("/orders", json={
            "trader_id": "api_buyer",
            "symbol": "TCS",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 50,
            "price": 3200.0,
        })
        assert res.status_code == 201
        assert res.json()["status"] == "FILLED"

        # Check trades endpoint
        trades_res = client.get("/trades?symbol=TCS")
        assert trades_res.status_code == 200
        trades = trades_res.json()
        assert len(trades) >= 1
        assert trades[0]["symbol"] == "TCS"
        assert trades[0]["quantity"] == 50
        assert trades[0]["execution_price"] == 3200.0

    def test_market_summary_endpoint(self):
        res = client.get("/market/TCS")
        assert res.status_code == 200
        data = res.json()
        assert data["symbol"] == "TCS"
        assert data["last_price"] == 3200.0

    def test_invalid_order_rejected_with_400(self):
        bad_payload = {
            "trader_id": "api_trader_1",
            "symbol": "INFY",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": 10,
            "price": 999999999.0  # Lacks sufficient cash
        }
        res = client.post("/orders", json=bad_payload)
        assert res.status_code == 400
        assert "insufficient cash" in res.json()["detail"]

    def test_companies_endpoints(self):
        # 1. Fetch all companies
        res = client.get("/companies")
        assert res.status_code == 200
        companies = res.json()
        assert len(companies) >= 50
        assert any(c["symbol"] == "RELIANCE" for c in companies)
        assert any(c["symbol"] == "TATAMOTORS" for c in companies)

        # 2. Search companies
        search_res = client.get("/companies?search=bank")
        assert search_res.status_code == 200
        banks = search_res.json()
        assert any(c["symbol"] == "HDFCBANK" for c in banks)
        assert any(c["symbol"] == "SBIN" for c in banks)

        # 3. Filter by sector
        sec_res = client.get("/companies?sector=Automobile")
        assert sec_res.status_code == 200
        autos = sec_res.json()
        assert any(c["symbol"] == "MARUTI" for c in autos)

        # 4. Get single company detail
        tcs_res = client.get("/companies/TCS")
        assert tcs_res.status_code == 200
        tcs_data = tcs_res.json()
        assert tcs_data["symbol"] == "TCS"
        assert "Tata Consultancy Services" in tcs_data["name"]
        assert tcs_data["reference_price"] == 4150.0

        # 404 for unknown company
        notfound_res = client.get("/companies/UNKNOWNXYZ")
        assert notfound_res.status_code == 404

    def test_seed_orderbook_liquidity_and_trader_filter(self):
        # Seed liquidity for WIPRO
        seed_res = client.post("/orderbook/WIPRO/seed?levels=5&force=true")
        assert seed_res.status_code == 200
        seed_data = seed_res.json()
        assert seed_data["symbol"] == "WIPRO"
        assert seed_data["status"] == "seeded"
        assert seed_data["bids_placed"] == 5
        assert seed_data["asks_placed"] == 5
        assert seed_data["best_bid"] < seed_data["best_ask"]

        # Fetch populated order book
        book_res = client.get("/orderbook/WIPRO")
        assert book_res.status_code == 200
        book = book_res.json()
        assert len(book["bids"]) >= 5
        assert len(book["asks"]) >= 5
        assert book["total_bid_volume"] > 0
        assert book["total_ask_volume"] > 0

        # Verify GET /orders supports trader_id filter
        mm_orders = client.get("/orders?symbol=WIPRO&trader_id=market_maker_bid&limit=20")
        assert mm_orders.status_code == 200
        orders_list = mm_orders.json()
        assert len(orders_list) >= 5
        assert all(o["trader_id"] == "market_maker_bid" for o in orders_list)
