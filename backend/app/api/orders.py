"""Order placement and cancellation API routes."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.exceptions import ChronosMatchException, OrderNotFoundError
from app.database.connection import get_db
from app.schemas.order import OrderCancelResponse, OrderCreate, OrderResponse
from app.services.order_service import trading_service

router = APIRouter(tags=["Orders"])


@router.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def place_order(payload: OrderCreate, db: Session = Depends(get_db)):
    """Place a new LIMIT or MARKET order into the matching engine."""
    try:
        return trading_service.place_order(payload, db=db)
    except ChronosMatchException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/orders", response_model=List[OrderResponse])
def get_orders(
    symbol: Optional[str] = Query(None, description="Optional symbol filter"),
    trader_id: Optional[str] = Query(None, description="Optional trader account ID filter"),
    limit: int = Query(50, ge=1, le=500, description="Max orders to return"),
):
    """List recent and active orders."""
    orders = trading_service.get_orders(symbol=symbol, trader_id=trader_id, limit=limit)
    return [
        OrderResponse(
            order_id=o.order_id,
            trader_id=o.trader_id,
            symbol=o.symbol,
            side=o.side,
            order_type=o.order_type,
            quantity=o.quantity,
            remaining_quantity=o.remaining_quantity,
            filled_quantity=o.filled_quantity,
            price=o.price,
            timestamp=o.timestamp,
            sequence=o.sequence,
            status=o.status,
        )
        for o in orders
    ]


@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order_by_id(order_id: str):
    """Retrieve details and status for a specific order."""
    try:
        o = trading_service.get_order(order_id)
        return OrderResponse(
            order_id=o.order_id,
            trader_id=o.trader_id,
            symbol=o.symbol,
            side=o.side,
            order_type=o.order_type,
            quantity=o.quantity,
            remaining_quantity=o.remaining_quantity,
            filled_quantity=o.filled_quantity,
            price=o.price,
            timestamp=o.timestamp,
            sequence=o.sequence,
            status=o.status,
        )
    except OrderNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.delete("/orders/{order_id}", response_model=OrderCancelResponse)
def cancel_order(order_id: str, db: Session = Depends(get_db)):
    """Cancel an active resting order."""
    try:
        return trading_service.cancel_order(order_id, db=db)
    except OrderNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except ChronosMatchException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
