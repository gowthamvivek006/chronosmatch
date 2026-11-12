"""AI Trading Assistant API Router."""
from typing import List, Optional
from fastapi import APIRouter, Query
from app.schemas.assistant import AssistantChatRequest, AssistantChatResponse
from app.services.assistant_service import assistant_service

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])


@router.post("/chat", response_model=AssistantChatResponse)
def assistant_chat(request: AssistantChatRequest) -> AssistantChatResponse:
    """Send message to the AI Trading Copilot and receive intelligent market/trade guidance."""
    return assistant_service.process_chat(request)


@router.get("/suggested-prompts", response_model=List[str])
def get_suggested_prompts(
    symbol: Optional[str] = Query("INFY", description="Currently selected ticker symbol"),
    trader_id: Optional[str] = Query("trader_alice", description="Active account identifier")
) -> List[str]:
    """Retrieve contextual starter prompts based on active symbol and user profile."""
    sym = symbol.upper()
    return [
        f"Analyze {sym} order book and spread",
        f"Buy 50 shares of {sym}",
        "Show my cash balance and portfolio",
        "What are the top IT and Banking companies?",
        "Explain FIFO matching priority",
        f"Why was my market order for {sym} cancelled?",
    ]
