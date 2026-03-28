from langgraph.prebuilt import ToolNode, tools_condition
from src.tools.calculator_tool import calculator_tool
from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import InMemorySaver 
from functools import lru_cache

from src.agent.state import AgentState
from src.core.logger import get_logger
from src.agent.orchestrator import orchestrator_node
from src.worker.calculator import calculator_node
from src.worker.finalizer import finalizer_node

logger = get_logger(__name__)

ALL_GRAPH_TOOLS = [calculator_tool]

def _route_from_orchestrator(state: AgentState) -> str:
    return state.get("next_node", "finalizer")

@lru_cache(maxsize=1)
def get_graph():
    builder = StateGraph(AgentState)

    tool_node = ToolNode(ALL_GRAPH_TOOLS)
    builder.add_node("tools", tool_node)
    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("calculator", calculator_node)
    builder.add_node("finalizer", finalizer_node)

    builder.add_conditional_edges(
        "calculator", 
        tools_condition, 
        {
            "tools": "tools",
             END: "orchestrator" 
        }
    )
    builder.add_edge("tools", "calculator")
    builder.add_edge(START, "orchestrator")
    builder.add_conditional_edges(
        "orchestrator",
        _route_from_orchestrator,
        {
            "calculator": "calculator",
            "finalizer": "finalizer"
        }
    )
    builder.add_edge("finalizer", END)
    
    checkpointer = InMemorySaver()
    graph = builder.compile(checkpointer=checkpointer)
    return graph
