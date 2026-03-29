from mem0 import AsyncMemoryClient
from typing import List
import datetime


from src.core.config import settings
from src.core.logger import get_logger
from src.agent.llm_client import LLMClient

logger = get_logger(__name__)   

class AgentMemory:
    def __init__(self):
        self.mem0_api_key = settings.mem0_api_key
        if not self.mem0_api_key:
            raise ValueError("MEM0_API_KEY is missing")
        self.client = AsyncMemoryClient(api_key=self.mem0_api_key)

        custom_categories = [
            {"short_term": "Session-specific conversation details"},
            {"long_term": "User preferences, personal facts, important decisions"}
        ]       
        self.client.project.update(custom_categories=custom_categories)
           
        self.llm = LLMClient()
        self.expiration_day = settings.config_yaml.get("mem0", {}).get("expiration_day", 7)
        
    async def save_conversation(self, messages: List[dict], user_id: str, session_id: str):
        """
        Saves the newest conversation turns. 
        """

        try:
            expiration_date=str(datetime.datetime.now().date() + datetime.timedelta(days=self.expiration_day))
            await self.client.add(
                messages,
                user_id=user_id,
                run_id=session_id,
                expiration_date=expiration_date,
                categories=["short_term"]
            )

            await self.client.add(
                messages,
                user_id=user_id,
                categories=["long_term"]
            )
    
            logger.info(f"Saved memory for session {session_id}")
        except Exception as e:
            logger.error("Failed to save memory", exc_info=True, error=str(e))
            raise

    async def get_short_term_memory(self, session_id: str, user_id: str) -> list:
        """Fetches short term memories of each session."""
        try:
            short_term = await self.client.get_all(
                filters={
                    "AND": [
                        {"user_id": user_id},
                        {"run_id": session_id},
                          {"categories": {"in": ["short_term"]}} 
                    ]
                }
            )
            messages = []
            for m in short_term.get("results", []):
                messages.append(m.get("memory"))
            
            return messages
        except Exception as e:
            logger.error("Failed to get short term memory", exc_info=True, error=str(e))
            raise e

    async def get_long_term_memory(self, user_id: str) -> list:
        """Fetches long term memories of each session."""
        try:
            long_term = await self.client.get_all(
                filters={
                    "AND": [
                        {"user_id": user_id},
                          {"categories": {"in": ["long_term"]}}
                    ]
                }
            )
            messages = []
            for m in long_term.get("results", []):
                messages.append(m.get("memory"))
            
            return messages
        except Exception as e:
            logger.error("Failed to get long term memory", exc_info=True, error=str(e))
            raise e

