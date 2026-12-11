"""Authentication API with password rules and registration."""
import re
import secrets
from fastapi import APIRouter, HTTPException, status

from app.database.models import hash_password, verify_password
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest
from app.services.order_service import trading_service
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
_MEMORY_USERS = {}

for _email, _password, _name, _account_id in [
    ("alice@chronosmatch.com", "alice123", "Alice Trader", "trader_alice"),
    ("bob@chronosmatch.com", "bob123", "Bob Trader", "trader_bob"),
    ("demo@chronosmatch.com", "demo123", "Demo Trader", "demo_trader"),
]:
    _MEMORY_USERS[_email] = {
        "email": _email, "password_hash": hash_password(_password),
        "full_name": _name, "account_id": _account_id,
    }


def _clean_email(email: str) -> str:
    cleaned = email.strip().lower()
    if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", cleaned):
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")
    return cleaned


def _validate_password(password: str):
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must contain at least 8 characters.")
    if not re.search(r"[A-Z]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one uppercase letter.")
    if not re.search(r"[a-z]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one lowercase letter.")
    if not re.search(r"\d", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one number.")
    if not re.search(r"[^A-Za-z0-9]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one special character.")


def _make_response(user, message: str) -> AuthResponse:
    trading_service.portfolio.get_or_create_account(
        user["account_id"], initial_cash=1_000_000.0,
        initial_holdings={sym: 500 for sym in settings.SUPPORTED_SYMBOLS},
    )
    return AuthResponse(
        access_token=secrets.token_urlsafe(32), token_type="bearer",
        email=user["email"], account_id=user["account_id"],
        full_name=user["full_name"], message=message,
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    email = _clean_email(payload.email)
    _validate_password(payload.password)
    if email in _MEMORY_USERS:
        raise HTTPException(status_code=409, detail="An account with this email already exists. Please sign in.")
    account_id = payload.account_id.strip() if payload.account_id else f"trader_{email.split('@')[0]}"
    account_id = re.sub(r"[^a-zA-Z0-9_]", "_", account_id)
    user = {
        "email": email, "password_hash": hash_password(payload.password),
        "full_name": payload.full_name.strip() if payload.full_name else account_id,
        "account_id": account_id,
    }
    _MEMORY_USERS[email] = user
    return _make_response(user, f"Account created successfully for {email}.")


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest):
    email = _clean_email(payload.email)
    user = _MEMORY_USERS.get(email)
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password. Please register or verify your credentials.")
    return _make_response(user, f"Welcome back, {user['full_name']}!")


@router.get("/demo-users")
def get_demo_users():
    return [
        {"name": "Alice Trader", "email": "alice@chronosmatch.com", "password": "alice123", "account_id": "trader_alice", "role": "Liquidity Maker / Institutional"},
        {"name": "Bob Trader", "email": "bob@chronosmatch.com", "password": "bob123", "account_id": "trader_bob", "role": "Active Trader / Sweeper"},
        {"name": "Demo Trader", "email": "demo@chronosmatch.com", "password": "demo123", "account_id": "demo_trader", "role": "General Retail Demo"},
    ]
