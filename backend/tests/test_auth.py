"""Unit tests for user authentication, login, and registration."""
import time
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_demo_users_endpoint():
    res = client.get("/auth/demo-users")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 3
    assert any(u["email"] == "alice@chronosmatch.com" for u in data)


def test_login_demo_user():
    payload = {
        "email": "alice@chronosmatch.com",
        "password": "alice123",
    }
    res = client.post("/auth/login", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["email"] == "alice@chronosmatch.com"
    assert data["account_id"] == "trader_alice"
    assert "access_token" in data


def test_login_wrong_password_fails():
    payload = {
        "email": "alice@chronosmatch.com",
        "password": "wrong_password_xyz",
    }
    res = client.post("/auth/login", json=payload)
    assert res.status_code == 401


def test_register_new_user():
    email = f"newtrader_{int(time.time() * 1000)}@example.com"
    payload = {
        "email": email,
        "password": "securepassword123",
        "full_name": "New Quantitative Trader",
    }
    res = client.post("/auth/register", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == email
    assert "access_token" in data

    # Attempt to register duplicate email should fail with 400
    res_dup = client.post("/auth/register", json=payload)
    assert res_dup.status_code == 400
