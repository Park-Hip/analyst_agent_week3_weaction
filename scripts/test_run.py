import asyncio
from langchain.messages import HumanMessage
from src.agent.graph import get_graph
from src.core.logger import get_logger

logger = get_logger(__name__)

async def run_test():
    app_graph = get_graph()
    
    initial_state = {
        "messages": [HumanMessage(content="Tính 2+3 bằng mấy")],
        "llm_calls": 0
    }
    
    logger.info("INIT: Testing")
    
    try:
        # astream() yields an update dictionary every time a Node finishes!
        async for output_chunk in app_graph.astream(initial_state):
            
            for node_name, state_update in output_chunk.items():
                logger.info(f"--- [FINISHED NODE: {node_name}] ---")
                
                logger.info(f"Node {node_name} updated: {state_update}")
                         
                if "last_error" in state_update and state_update["last_error"]:
                    logger.warning(f"Self-Correction Triggered: {state_update['last_error']}")
                
    except Exception as e:
        logger.error(f"FATAL: Graph execution crashed: {e}")

if __name__ == "__main__":
    # Ensure your Groq keys load perfectly before running
    from dotenv import load_dotenv
    load_dotenv()
    
    asyncio.run(run_test())
