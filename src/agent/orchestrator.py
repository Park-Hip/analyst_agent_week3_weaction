from typing import Literal
from pydantic import BaseModel, Field

from src.agent.state import AgentState
from src.agent.llm_client import LLMClient
from src.core.config import settings
from src.core.logger import get_logger

logger = get_logger(__name__)

class OrchestratorDecision(BaseModel):
    next_worker: Literal["calculator", "finalizer"] = Field(
        description="Route to the next node in the LangGraph workflow."
    )
    reasoning: str = Field(description="Concise routing rationale. Do not add reasoning when generating final answer")


system_prompt = settings.prompts_yaml.get("orchestration", {}).get("orchestrator", "You are a orchestrator")

async def orchestrator_node(state: AgentState):
    try:
        client = LLMClient()

        sys_msg = {"role": "system", "content": system_prompt}
        messages = [sys_msg] + state["messages"]

        orchestrator_chain = client._llm.bind_tools([], tool_choice='none').with_structured_output(OrchestratorDecision)
        response = await orchestrator_chain.ainvoke(messages)

        return {
            "next_node": response.next_worker,
        }
    except Exception as e:
        logger.error(f"Orchestrator Routing Failure", error = {str(e)}, exc_info=True)
        fallback_msg = {
            "role": "assistant",
            "content": "Internal Error: Supervisor failed to route. Please ask user to clarify or try again."
        }
        
        return {
            "next_node": "finalizer", 
            "messages": [fallback_msg] 
        }
        

