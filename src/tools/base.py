# src/tools/base.py
from typing import Any, Type
from pydantic import BaseModel
from langchain_core.tools import BaseTool
from src.core.logger import get_logger

logger = get_logger(__name__)

class BaseAgentTool(BaseTool):
    """
    Enterprise Base Tool Class.
    Enforces Pydantic schemas, unified error handling, and structured logging.
    """
    name: str
    description: str
    args_schema: Type[BaseModel]

    def _run(self, *args: Any, **kwargs: Any) -> Any:
        try:
            logger.info(f"Executing tool '{self.name}' with args: {kwargs}")
            result = self.execute(**kwargs)
            logger.info(f"Tool '{self.name}' succeeded.")
            return result
            
        except Exception as e:
            error_msg = f"Tool '{self.name}' encountered an error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return error_msg
            
    async def _arun(self, *args: Any, **kwargs: Any) -> Any:
        try:
            logger.info(f"Executing tool '{self.name}' asynchronously with args: {kwargs}")
            result = self.execute(**kwargs)
            logger.info(f"Tool '{self.name}' succeeded.")
            return result
            
        except Exception as e:
            error_msg = f"Tool '{self.name}' encountered an error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return error_msg

    def execute(self, **kwargs) -> Any:
        """Child classes must override this with their core logic."""
        raise NotImplementedError("Child tool must implement execute()")
