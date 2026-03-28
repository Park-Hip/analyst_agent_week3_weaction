from __future__ import annotations

import operator
from typing import Annotated, Optional, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    llm_calls: Annotated[int, operator.add]
    tools_called: Annotated[list[str], operator.add]
    route_history: Annotated[list[str], operator.add]
    next_node: str               
    last_error: Optional[str]   
    final_answer: Optional[str]
    session_id: str
    user_query: str



