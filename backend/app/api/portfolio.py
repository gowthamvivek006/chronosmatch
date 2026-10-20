"""Account and portfolio API routes."""
from fastapi import APIRouter, HTTPException, status
from app.schemas.account import AccountCreate, AccountResponse, PortfolioPosition, PortfolioResponse
from app.services.order_service import trading_service

router = APIRouter(tags=["Accounts & Portfolio"])


@router.get("/portfolio/{account_id}", response_model=PortfolioResponse)
def get_portfolio(account_id: str):
    """Retrieve comprehensive portfolio positions and valuation for an account."""
    data = trading_service.get_portfolio(account_id)
    return PortfolioResponse(
        account_id=data["account_id"],
        cash_balance=data["cash_balance"],
        locked_cash=data["locked_cash"],
        available_cash=data["available_cash"],
        total_market_value=data["total_market_value"],
        positions=[
            PortfolioPosition(
                symbol=p["symbol"],
                quantity=p["quantity"],
                locked_quantity=p["locked_quantity"],
                available_quantity=p["available_quantity"],
                last_price=p["last_price"],
                market_value=p["market_value"],
            )
            for p in data["positions"]
        ],
    )


@router.get("/accounts/{account_id}", response_model=AccountResponse)
def get_account(account_id: str):
    """Retrieve account balance and holding snapshot."""
    acc = trading_service.portfolio.get_account(account_id)
    if not acc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Account '{account_id}' was not found."
        )
    return AccountResponse(
        account_id=acc.account_id,
        cash_balance=acc.cash_balance,
        locked_cash=acc.locked_cash,
        available_cash=acc.available_cash,
        holdings=acc.holdings,
        locked_holdings=acc.locked_holdings,
    )


@router.post("/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_or_seed_account(payload: AccountCreate):
    """Create or reset a simulated account with starting cash and holdings."""
    acc = trading_service.portfolio.get_or_create_account(
        account_id=payload.account_id,
        initial_cash=payload.initial_cash,
        initial_holdings=payload.initial_holdings,
    )
    return AccountResponse(
        account_id=acc.account_id,
        cash_balance=acc.cash_balance,
        locked_cash=acc.locked_cash,
        available_cash=acc.available_cash,
        holdings=acc.holdings,
        locked_holdings=acc.locked_holdings,
    )
