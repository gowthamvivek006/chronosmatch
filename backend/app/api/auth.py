"""Authentication API endpoints with a serverless in-memory fallback."""
import re
import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database.connection import get_db
from app.database.models import UserDB, hash_password, verify_password
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest
from app.services.order_service import trading_service

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Vercel's serverless filesystem is read-only. This fallback keeps demo
# registration/login working when the configured SQLite database is unavailable.
# For durable accounts across separate serverless instances, configure PostgreSQL.
_MEMORY_USERS = {}
for _email, _password, _name, _account_id in [
    ("alice@chronosmatch.com", "alice123", "Alice Trader", "trader_alice"),
    ("bob@chronosmatch.com", "bob123", "Bob Trader", "trader_bob"),
    ("demo@chronosmatch.com", "demo123", "Demo Trader", "demo_trader"),
]:
    _MEMORY_USERS[_email] = {
        "email": _email,
        "password_hash": hash_password(_password),
        "full_name": _name,
        "account_id": _account_id,
    }


def _clean_email(email: str) -> str:
    cleaned = email.strip().lower()
    if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", cleaned):
        raise HTTPException(status_code=400, detail="Invalid email format. Please provide a valid email address.")
    return cleaned


def _auth_response(user, message: str) -> AuthResponse:
    trading_service.portfolio.get_or_create_account(user["account_id"])
    return AuthResponse(
        access_token=secrets.token_urlsafe(32),
        token_type="bearer",
        email=user["email"],
        account_id=user["account_id"],
        full_name=user["full_name"] or user["account_id"],
        message=message,
    )


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate using the database when available, otherwise demo memory users."""
    email = _clean_email(payload.email)
    user = None
    try:
        db_user = db.query(UserDB).filter(UserDB.email == email).first()
        if db_user and verify_password(payload.password, db_user.password_hash):
            return _auth_response({
                "email": db_user.email,
                "account_id": db_user.account_id,
                "full_name": db_user.full_name,
            }, f"Welcome back, {db_user.full_name or db_user.account_id}!")
    except SQLAlchemyError:
        db.rollback()

    user = _MEMORY_USERS.get(email)
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password. Please register or verify your credentials.")
    return _auth_response(user, f"Welcome back, {user['full_name']}!")


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Register a trader; use in-memory storage when SQLite is unavailable on serverless."""
    email = _clean_email(payload.email)
    try:
        existing = db.query(UserDB).filter(UserDB.email == email).first()
        if existing:
            raise HTTPException(status_code=400, detail="An account with this email already exists. Please sign in instead.")

        account_id = payload.account_id.strip() if payload.account_id else f"trader_{email.split('@')[0]}"
        account_id = re.sub(r"[^a-zA-Z0-9_]", "_", account_id)
        new_user = UserDB(
            email=email,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name.strip() if payload.full_name else account_id,
            account_id=account_id,
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        user = {
            "email": new_user.email,
            "account_id": new_user.account_id,
            "full_name": new_user.full_name,
        }
        from app.core.config import settings
        trading_service.portfolio.get_or_create_account(
            account_id=account_id,
            initial_cash=1_000_000.0,
            initial_holdings={sym: 500 for sym in settings.SUPPORTED_SYMBOLS},
        )
        return _auth_response(user, f"Account created successfully for {email}.")
    except HTTPException:
        raise
    except SQLAlchemyError:
        db.rollback()

    if email in _MEMORY_USERS:
        raise HTTPException(status_code=400, detail="An account with this email already exists. Please sign in instead.")

    account_id = payload.account_id.strip() if payload.account_id else f"trader_{email.split('@')[0]}"
    account_id = re.sub(r"[^a-zA-Z0-9_]", "_", account_id)
    user = {
        "email": email,
        "password_hash": hash_password(payload.password),
        "full_name": payload.full_name.strip() if payload.full_name else account_id,
        "account_id": account_id,
    }
    _MEMORY_USERS[email] = user

    from app.core.config import settings
    trading_service.portfolio.get_or_create_account(
        account_id=account_id,
        initial_cash=1_000_000.0,
        initial_holdings={sym: 500 for sym in settings.SUPPORTED_SYMBOLS},
    )
    return _auth_response(user, f"Account created successfully for {email}.")


@router.get("/demo-users")
def get_demo_users():
    """Retrieve pre-configured demo user accounts for rapid testing."""
    return [
        {"name": "Alice Trader", "email": "alice@chronosmatch.com", "password": "alice123", "account_id": "trader_alice", "role": "Liquidity Maker / Institutional"},
        {"name": "Bob Trader", "email": "bob@chronosmatch.com", "password": "bob123", "account_id": "trader_bob", "role": "Active Trader / Sweeper"},
        {"name": "Demo Trader", "email": "demo@chronosmatch.com", "password": "demo123", "account_id": "demo_trader", "role": "General Retail Demo"},
    ]
]
