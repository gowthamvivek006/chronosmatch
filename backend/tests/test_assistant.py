"""Unit tests for the AI Trading Assistant."""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_assistant_general_help():
    payload = {
        "message": "hello what can you do?",
        "trader_id": "trader_alice",
        "current_symbol": "INFY"
    }
    res = client.post("/assistant/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "Chronos AI" in data["reply"]
    assert len(data["suggested_actions"]) >= 1


def test_assistant_company_lookup():
    payload = {
        "message": "tell me about Tata Consultancy Services",
        "trader_id": "trader_alice",
        "current_symbol": "INFY"
    }
    res = client.post("/assistant/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "TCS" in data["reply"]
    assert any(a["action_type"] == "set_symbol" and a["payload"].get("symbol") == "TCS" for a in data["suggested_actions"])


def test_assistant_portfolio_query():
    payload = {
        "message": "what is my current cash balance and portfolio?",
        "trader_id": "trader_alice",
        "current_symbol": "INFY"
    }
    res = client.post("/assistant/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "Cash Balance" in data["reply"]
    assert "trader_alice" in data["reply"]


def test_assistant_sector_query():
    payload = {
        "message": "show me banking stocks",
        "trader_id": "trader_alice",
        "current_symbol": "INFY"
    }
    res = client.post("/assistant/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "Banking" in data["reply"]
    assert "HDFCBANK" in data["reply"] or "ICICIBANK" in data["reply"]


def test_assistant_trade_intent():
    payload = {
        "message": "I want to buy 20 shares of RELIANCE at 2950",
        "trader_id": "trader_alice",
        "current_symbol": "INFY"
    }
    res = client.post("/assistant/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "Trade Plan: BUY 20 shares of RELIANCE" in data["reply"]
    assert any(a["action_type"] == "prefill_order" for a in data["suggested_actions"])


def test_assistant_order_book_inquiry():
    payload = {
        "message": "what is the spread and order book depth?",
        "trader_id": "trader_alice",
        "current_symbol": "INFY"
    }
    res = client.post("/assistant/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "Order Book" in data["reply"]


def test_assistant_educational_concepts():
    payload = {
        "message": "explain FIFO priority and zero-copy latency",
        "trader_id": "trader_alice",
        "current_symbol": "INFY"
    }
    res = client.post("/assistant/chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "Zero-Copy" in data["reply"] or "Price-Time Priority" in data["reply"]


def test_assistant_suggested_prompts():
    res = client.get("/assistant/suggested-prompts?symbol=TCS&trader_id=trader_alice")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 4
    assert any("TCS" in p for p in data)
