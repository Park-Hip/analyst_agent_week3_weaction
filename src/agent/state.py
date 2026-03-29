import operator
from typing import Annotated, Optional, TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list[dict], add_messages]
    next_node: str               
    last_error: Optional[str]   




