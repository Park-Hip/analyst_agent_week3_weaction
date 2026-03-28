from typing import Any
from pydantic import BaseModel, Field

class AgentQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="The user's question or instruction.")
    session_id: str = Field(default="default-session", description="Conversation session identifier.")
    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentQueryResponse(BaseModel):
    answer: str
    session_id: str
    latency_ms: float
    tokens_used: int
    tools_called: list[str] = Field(default_factory=list)
    route_history: list[str] = Field(default_factory=list)
    truncated_input: bool = False
    requires_human_approval: bool = False
    status: str = "ok"
