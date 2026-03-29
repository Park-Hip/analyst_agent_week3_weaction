from langchain_groq import ChatGroq
from typing import List

from src.core.config import settings
from src.core.logger import get_logger


logger = get_logger(__name__)

class LLMClient:
    def __init__(self) -> None:
        self.api_key = settings.groq_api_key
        if not self.api_key:
           raise ValueError("GROQ_API_KEY is missing.")

        self.model = settings.config_yaml.get("groq", {}).get("model", "qwen/qwen3-32b")
        self.temperature = settings.config_yaml.get("groq", {}).get("temperature", "0")
        self.max_tokens = settings.config_yaml.get("groq", {}).get("max_tokens", 2048)
        self._llm = None

        if self.api_key:
            self._llm = ChatGroq(
                groq_api_key=self.api_key,
                model=self.model,
                reasoning_format="parsed",
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
    
    async def agenerate(self, messages: List[dict]):
        try:
            response = await self._llm.ainvoke(messages)
            return response.content
        except Exception as e:
            logger.error("LLMClient failed to agenerate.", error=str(e), exc_info=True)
            raise e
    



