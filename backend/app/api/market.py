"""Market data and trade history API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from app.core.companies import get_all_companies, get_company
from app.schemas.trade import TradeResponse
from app.services.order_service import trading_service

router = APIRouter(tags=["Market Data"])


@router.get("/companies")
def list_trading_companies(
    search: Optional[str] = Query(None, description="Search ticker symbol or company name"),
    sector: Optional[str] = Query(None, description="Filter by industry sector"),
):
    """Retrieve all actively traded companies and their live market metrics."""
    companies = get_all_companies()
    
    if sector and sector.lower() != "all":
        sec_lower = sector.lower()
        companies = [c for c in companies if sec_lower in c["sector"].lower() or sec_lower in c.get("category", "").lower()]
        
    if search:
        q = search.strip().lower()
        companies = [
            c for c in companies
            if q in c["symbol"].lower() or q in c["name"].lower() or q in c["sector"].lower()
        ]
        
    result = []
    for c in companies:
        summary = trading_service.get_market_summary(c["symbol"])
        result.append({
            **c,
            "last_price": summary.get("last_price") or c["reference_price"],
            "best_bid": summary.get("best_bid"),
            "best_ask": summary.get("best_ask"),
            "spread": summary.get("spread"),
            "total_volume": summary.get("total_volume", 0),
        })
    return result


@router.get("/companies/{symbol}")
def get_company_details(symbol: str):
    """Retrieve full company profile and live market status for a specific symbol."""
    comp = get_company(symbol)
    if not comp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company with symbol '{symbol}' not found in active trading catalog."
        )
    summary = trading_service.get_market_summary(comp["symbol"])
    return {
        **comp,
        "last_price": summary.get("last_price") or comp["reference_price"],
        "best_bid": summary.get("best_bid"),
        "best_ask": summary.get("best_ask"),
        "spread": summary.get("spread"),
        "total_volume": summary.get("total_volume", 0),
    }


@router.get("/orderbook/{symbol}")
def get_orderbook(symbol: str):
    """Retrieve full order book depth (top bids and asks) and spread."""
    return trading_service.get_order_book(symbol)


@router.post("/orderbook/{symbol}/seed")
def seed_symbol_orderbook(
    symbol: str,
    levels: int = Query(5, ge=1, le=10, description="Number of bid and ask price tiers to generate"),
    force: bool = Query(False, description="Whether to add more liquidity even if book is populated"),
):
    """Seed realistic market maker resting liquidity for a specific symbol to populate the Level 2 order book."""
    return trading_service.seed_liquidity(symbol, levels=levels, force=force)


@router.post("/orderbook/seed-all")
def seed_all_orderbooks(
    symbols: Optional[str] = Query(None, description="Comma-separated list of symbols (default: flagship 6)"),
    levels: int = Query(5, ge=1, le=10),
):
    """Seed resting liquidity across multiple active trading symbols simultaneously."""
    from app.core.config import settings
    target_symbols = [s.strip().upper() for s in symbols.split(",")] if symbols else ["INFY", "TCS", "RELIANCE", "HDFCBANK", "ICICIBANK", "TATAMOTORS"]
    results = {}
    for sym in target_symbols:
        results[sym] = trading_service.seed_liquidity(sym, levels=levels)
    return {"status": "success", "seeded": results}


@router.get("/market/{symbol}")
def get_market_summary(symbol: str):
    """Retrieve market summary including best bid, best ask, last price, and volume."""
    return trading_service.get_market_summary(symbol)


@router.get("/trades", response_model=List[TradeResponse])
def get_trades(
    symbol: Optional[str] = Query(None, description="Optional symbol filter"),
    limit: int = Query(50, ge=1, le=500, description="Max trades to return"),
):
    """List recent executed trades."""
    trades = trading_service.get_trades(symbol=symbol, limit=limit)
    return [
        TradeResponse(
            trade_id=t.trade_id,
            symbol=t.symbol,
            buy_order_id=t.buy_order_id,
            sell_order_id=t.sell_order_id,
            buyer_id=t.buyer_id,
            seller_id=t.seller_id,
            quantity=t.quantity,
            execution_price=t.execution_price,
            total_value=t.total_value,
            timestamp=t.timestamp,
            maker_order_id=t.maker_order_id,
            taker_order_id=t.taker_order_id,
        )
        for t in trades
    ]


@router.get("/trades/{trade_id}", response_model=TradeResponse)
def get_trade_by_id(trade_id: str):
    """Get trade execution details by trade_id."""
    trade = trading_service.get_trade_by_id(trade_id)
    if not trade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Trade '{trade_id}' not found."
        )
    return TradeResponse(
        trade_id=trade.trade_id,
        symbol=trade.symbol,
        buy_order_id=trade.buy_order_id,
        sell_order_id=trade.sell_order_id,
        buyer_id=trade.buyer_id,
        seller_id=trade.seller_id,
        quantity=trade.quantity,
        execution_price=trade.execution_price,
        total_value=trade.total_value,
        timestamp=trade.timestamp,
        maker_order_id=trade.maker_order_id,
        taker_order_id=trade.taker_order_id,
    )
