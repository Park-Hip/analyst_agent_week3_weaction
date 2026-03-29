from langchain_core import messages
import time
import asyncio
from langfuse import observe

from src.agent.graph import get_graph
from src.api.schemas import AgentQueryResponse
from src.agent.memory import AgentMemory
from src.core.logger import get_logger
from src.core.langfuse import get_langfuse_client, get_langfuse_handler

logger = get_logger(__name__)

langfuse = get_langfuse_client()
langfuse_handler = get_langfuse_handler()

class AgentRunner:
    def __init__(self):
        self.memory = AgentMemory()

    async def run_agent_workflow(self, query: str, session_id: str, user_id: str) -> AgentQueryResponse:
        try:
            start_time = time.time()

            self.graph = await get_graph() 

            input = await self._build_input(query, session_id, user_id)
            final_state = await self.graph.ainvoke(
                input,
                config={"callbacks":[langfuse_handler]}
            )
            
            final_message = final_state["messages"][-1].content

            new_turns = [
                {"role": "user", "content": query},
                {"role": "assistant", "content": final_message}
            ]
            await self.memory.save_conversation(new_turns, user_id, session_id)

            langfuse.flush()

            return AgentQueryResponse(
                answer=final_message,
                session_id=session_id,
                latency_ms=int((time.time() - start_time) * 1000),
                requires_human_approval=False,
                status="success"
            )
        except Exception as e:
            logger.error("Failed to run the graph", error=str(e), exc_info=True)
            raise e

    @observe() 
    async def _build_input(self, query: str, session_id: str, user_id: str):
        try:
            messages = []

            ltm = await self.memory.get_long_term_memory(user_id=user_id)
            formatted_ltm = "\n".join(ltm) if ltm else None
            if formatted_ltm:
                ltm_msg = {
                    "role": "system",
                    "content": f"User Preferences/Facts:\n{formatted_ltm}"
                }
                messages.append(ltm_msg)

            stm = await self.memory.get_short_term_memory(session_id=session_id, user_id=user_id)
            formatted_stm = "\n".join(stm) if stm else None
            if formatted_stm:
                stm_msg = {
                    "role": "system",
                    "content": f"Conversation history:\n{formatted_stm}"
                }
                messages.append(stm_msg)
        
            user_msg = {"role": "user", "content": query}
            messages.append(user_msg)
            
            input = {"messages": messages}
            return input

        except Exception as e:
            logger.error("Failed to build input", error=str(e), exc_info=True)
            raise e