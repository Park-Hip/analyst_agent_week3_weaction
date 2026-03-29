from fastapi import APIRouter, HTTPException
from langfuse import observe

from src.api.schemas import AgentQueryRequest, AgentQueryResponse
from src.core.logger import get_logger
from src.agent.agent_runner import AgentRunner

logger = get_logger(__name__)
router = APIRouter(prefix="/agent", tags=["Agent Operations"])

@router.post("/query", response_model=AgentQueryResponse)
@observe(as_type="generation")
async def query_agent(request: AgentQueryRequest):
    try:
        logger.info("Received agent query", session_id=request.session_id, user_id=request.user_id)

        runner = AgentRunner()
        result = await runner.run_agent_workflow(request.query, request.session_id, request.user_id)

        return result
    except Exception as e:
        logger.error(f"API Route Failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))