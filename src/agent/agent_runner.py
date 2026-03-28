import time
from langchain.messages import HumanMessage

from src.agent.graph import get_graph
from src.api.schemas import AgentQueryResponse
from src.core.logger import get_logger

class AgentRunner:
    def __init__(self):
        self.graph = get_graph()

    async def run_agent_workflow(self, query: str, session_id: str) -> AgentQueryResponse:
        try:
            start_time = time.time()
            
            inputs = {"messages": [HumanMessage(content=query)]}
            config = {"configurable": {"thread_id": session_id}}
            
            final_state = await self.graph.ainvoke(inputs, config=config)
            
            final_message = final_state["messages"][-1].content
            
            return AgentQueryResponse(
                answer=final_message,
                session_id=session_id,
                latency_ms=int((time.time() - start_time) * 1000),
                tokens_used=0, 
                tools_called=[],
                route_history=[],
                truncated_input=False,
                requires_human_approval=False,
                status="success"
            )
        except Exception as e:
            logger.error("Failed to run the graph", error=str(e))
            raise e