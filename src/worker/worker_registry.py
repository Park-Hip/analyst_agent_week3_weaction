from typing import List

from src.agent.llm_client import LLMClient
from src.agent.state import AgentState
from src.mcp.client import get_mcp_tools
from src.core.config import settings


def create_worker_agent(system_prompt: str, tool_names: List[str]):
    """
    Factory to create a specialized sub-agent.
    """
    
    llm_client = LLMClient()

    async def worker_node(state: AgentState):
        mcp_tools = await get_mcp_tools()

        worker_tools = [t for t in mcp_tools if t.name in tool_names]
        bound_model = llm_client._llm.bind_tools(worker_tools)

        sys_msg = {"role": "system", "content": system_prompt}
        messages = [sys_msg] + state["messages"]
        response = await bound_model.ainvoke(messages)
        
        return {
            "messages": [response],
        }

    return worker_node


