from typing import Optional
from pydantic import BaseModel


class SessionCreate(BaseModel):
    question_prompt: Optional[str] = None
    user_id: int = 1  # single-user MVP default


class FeedbackResponse(BaseModel):
    session_id: int
    clarity_score: int
    pace_score: int
    confidence_score: int
    structured_feedback: dict
    llm_provider_used: str
    prosody: dict


class TrendPoint(BaseModel):
    session_id: int
    created_at: str
    clarity_score: int
    pace_score: int
    confidence_score: int
    filler_rate_per_100_words: float
    wpm: float
