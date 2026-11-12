"""API router combining all subrouters."""
from fastapi import APIRouter
from app.api.assistant import router as assistant_router
from app.api.auth import router as auth_router
from app.api.market import router as market_router
from app.api.orders import router as orders_router
from app.api.portfolio import router as portfolio_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(orders_router)
api_router.include_router(market_router)
api_router.include_router(portfolio_router)
api_router.include_router(assistant_router)
