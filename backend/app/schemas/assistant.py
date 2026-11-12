"""Pydantic schemas for the AI Trading Assistant."""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message text")


class AssistantAction(BaseModel):
    label: str = Field(..., description="Button label shown to user")
    action_type: str = Field(..., description="Type of action: set_symbol, prefill_order, seed_liquidity, view_portfolio")
    payload: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Action arguments")


class AssistantChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="Trader query or prompt")
    trader_id: Optional[str] = Field(default="trader_alice", description="Account identifier")
    current_symbol: Optional[str] = Field(default="INFY", description="Currently selected stock symbol")
    history: Optional[List[ChatMessage]] = Field(default_factory=list, description="Recent conversation turns")


class AssistantChatResponse(BaseModel):
    reply: str = Field(..., description="AI Assistant response text")
    suggested_actions: Optional[List[AssistantAction]] = Field(default_factory=list, description="Interactive action buttons")
    quick_replies: Optional[List[str]] = Field(default_factory=list, description="Suggested next prompt chips")
    data_card: Optional[Dict[str, Any]] = Field(default=None, description="Optional structured analytical card")
