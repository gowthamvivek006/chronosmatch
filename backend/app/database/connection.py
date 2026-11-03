"""SQLAlchemy database connection and session management."""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# SQLite connection with thread check disabled for concurrent FastAPI handlers
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency for yielding database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all database tables on startup and seed default accounts/users."""
    from app.database import models  # noqa: F401
    Base.metadata.create_all(bind=engine)

    # Seed default authentication credentials if empty
    db = SessionLocal()
    try:
        from app.database.models import UserDB, hash_password
        default_users = [
            ("alice@chronosmatch.com", "alice123", "Alice Trader", "trader_alice"),
            ("bob@chronosmatch.com", "bob123", "Bob Trader", "trader_bob"),
            ("demo@chronosmatch.com", "demo123", "Demo Trader", "demo_trader"),
        ]
        for email, pwd, name, acc_id in default_users:
            existing = db.query(UserDB).filter(UserDB.email == email).first()
            if not existing:
                db.add(UserDB(
                    email=email,
                    password_hash=hash_password(pwd),
                    full_name=name,
                    account_id=acc_id,
                ))
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()
