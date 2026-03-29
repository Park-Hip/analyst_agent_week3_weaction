from typing import Any
from pydantic import BaseModel, Field

class AgentQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="The user's question or instruction.")
    session_id: str = Field(default="default-session", description="Conversation session identifier.")
    user_id: str = Field(description="User identifier.")
    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentQueryResponse(BaseModel):
    answer: str
    session_id: str
    latency_ms: float
    requires_human_approval: bool = False
    status: str = "ok"
