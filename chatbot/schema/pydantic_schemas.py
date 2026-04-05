from pydantic import BaseModel, HttpUrl
from typing import Optional, List


class UploadRequest(BaseModel):
    text: Optional[str] = None
    url: Optional[HttpUrl] = None


class UploadResponse(BaseModel):
    bot_id: str
    chunks_added: int


class ChatRequest(BaseModel):
    bot_id: str
    user_message: str
    conversation_history: Optional[List[dict]] = None


class ChatResponse(BaseModel):
    answer: str


class StatsResponse(BaseModel):
    total_messages: int
    avg_latency_ms: float
    estimated_cost_usd: float
    unanswered_questions: int