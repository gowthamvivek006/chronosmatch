"""Main entrypoint for ChronosMatch FastAPI application."""
import os
import sys

# Ensure backend root is on sys.path so 'app' is discoverable regardless of execution directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import settings
from app.core.logging import logger
from app.services.order_service import trading_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("ChronosMatch startup: serverless demo mode; persistent database initialization skipped.")
    # Auto-seed initial resting liquidity for flagship tickers so order books are populated on launch
    flagship_symbols = ["INFY", "TCS", "RELIANCE", "HDFCBANK", "ICICIBANK", "TATAMOTORS"]
    for sym in flagship_symbols:
        try:
            trading_service.seed_liquidity(sym, levels=5)
        except Exception as e:
            logger.warning("Auto-seed initial liquidity for %s failed: %s", sym, e)
    yield
    logger.info("ChronosMatch shutdown complete.")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://chronosmatch-frontend-swart.vercel.app", "https://chronosmatch-frontend-28uu.vercel.app"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Static frontend directory resolution
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))


@app.get("/", tags=["Root"])
def root(request: Request):
    """Root status endpoint or browser dashboard view."""
    accept = request.headers.get("accept", "")
    if "text/html" in accept and "application/json" not in accept:
        index_file = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
    return {
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "online",
        "description": settings.DESCRIPTION,
    }


# Register routes at both root and /api/v1 prefix for full compatibility
app.include_router(api_router)
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["Health"])
def health_check():
    """Health check and real-time engine telemetry."""
    telemetry = trading_service.engine.telemetry
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "telemetry": telemetry,
    }


# Static frontend dashboard mounting
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

    @app.get("/dashboard", tags=["Dashboard"])
    def get_dashboard():
        """Serve interactive demonstration trading dashboard."""
        index_file = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return {"message": "Frontend index.html not found"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
