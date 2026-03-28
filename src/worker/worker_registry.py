from src.agent.llm_client import LLMClient
from src.agent.state import AgentState
from src.core.config import settings
from langchain.messages import SystemMessage

def create_worker_agent(system_prompt: str, tools: list):
    """
    Factory to create a specialized sub-agent.
    """
    llm_client = LLMClient()
    bound_model = llm_client._llm.bind_tools(tools)


    async def worker_node(state: AgentState):
        sys_msg = SystemMessage(system_prompt)
        messages = [sys_msg] + state["messages"]
        response = await bound_model.ainvoke(messages)
        
        return {"messages": [response]}

    return worker_node


