"""Market data and trade history API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from app.schemas.trade import TradeResponse
from app.services.order_service import trading_service

router = APIRouter(tags=["Market Data"])


@router.get("/orderbook/{symbol}")
def get_orderbook(symbol: str):
    """Retrieve full order book depth (top bids and asks) and spread."""
    return trading_service.get_order_book(symbol)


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
