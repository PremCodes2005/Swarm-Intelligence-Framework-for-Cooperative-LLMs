from datetime import datetime

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    query: str = Field(min_length=3, max_length=5000)


class AgentResult(BaseModel):
    agent_name: str
    response: str
    response_time: float
    score: float | None = None
    evaluation: dict | None = None


class ConsensusResponse(BaseModel):
    score: float
    verifier_confidence: float
    selected_agent: str


class QueryResponse(BaseModel):
    query_id: int
    query: str
    category: str
    agents: list[AgentResult]
    consensus: ConsensusResponse
    final_response: str
    processing_time: float
    created_at: datetime


class FeedbackRequest(BaseModel):
    query_id: int
    rating: int = Field(ge=0, le=1)
    feedback_text: str = Field(default="", max_length=2000)
