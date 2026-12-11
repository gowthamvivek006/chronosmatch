"""Authentication API with password rules and email OTP verification."""
import os
import re
import secrets
import smtplib
import time
from email.message import EmailMessage
from fastapi import APIRouter, HTTPException, status

from app.database.models import hash_password, verify_password
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest
from app.services.order_service import trading_service
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
_MEMORY_USERS = {}
_PENDING_OTPS = {}
OTP_TTL_SECONDS = 300
OTP_RESEND_SECONDS = 60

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


def _send_email_otp(email: str, otp: str):
    host = os.getenv("SMTP_HOST")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM") or user
    port = int(os.getenv("SMTP_PORT", "587"))
    if not all([host, user, password, sender]):
        raise HTTPException(
            status_code=503,
            detail="Email OTP is not configured yet. Add SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD and SMTP_FROM to the Vercel backend environment variables.",
        )
    message = EmailMessage()
    message["Subject"] = "Your ChronosMatch verification code"
    message["From"] = sender
    message["To"] = email
    message.set_content(
        f"Your ChronosMatch verification code is {otp}. It expires in 5 minutes. "
        "Do not share this code with anyone."
    )
    try:
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls()
            server.login(user, password)
            server.send_message(message)
    except Exception:
        raise HTTPException(status_code=502, detail="Unable to send the verification email. Check the SMTP settings and try again.")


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


@router.post("/send-otp")
def send_registration_otp(payload: dict):
    email = _clean_email(str(payload.get("email", "")))
    if email in _MEMORY_USERS:
        raise HTTPException(status_code=409, detail="An account with this email already exists. Please sign in.")
    now = time.time()
    previous = _PENDING_OTPS.get(email)
    if previous and now - previous["sent_at"] < OTP_RESEND_SECONDS:
        wait = int(OTP_RESEND_SECONDS - (now - previous["sent_at"]))
        raise HTTPException(status_code=429, detail=f"Please wait {wait} seconds before requesting another code.")
    otp = f"{secrets.randbelow(1_000_000):06d}"
    _send_email_otp(email, otp)
    _PENDING_OTPS[email] = {"otp": otp, "expires_at": now + OTP_TTL_SECONDS, "sent_at": now}
    return {"message": "Verification code sent. Check your email. The code expires in 5 minutes."}


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    email = _clean_email(payload.email)
    _validate_password(payload.password)
    pending = _PENDING_OTPS.get(email)
    if not pending:
        raise HTTPException(status_code=400, detail="Request an email verification code first.")
    if time.time() > pending["expires_at"]:
        _PENDING_OTPS.pop(email, None)
        raise HTTPException(status_code=400, detail="Verification code expired. Request a new code.")
    if not secrets.compare_digest(str(payload.otp), pending["otp"]):
        raise HTTPException(status_code=400, detail="Incorrect verification code. Please try again.")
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
    _PENDING_OTPS.pop(email, None)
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
