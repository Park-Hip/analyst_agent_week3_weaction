from langfuse import get_client
from langfuse.langchain import CallbackHandler
import os

from src.core.config import settings
from src.core.logger import get_logger

logger = get_logger(__name__)

os.environ["LANGFUSE_PUBLIC_KEY"] = settings.langfuse_public_key
os.environ["LANGFUSE_SECRET_KEY"] = settings.langfuse_secret_key
os.environ["LANGFUSE_BASE_URL"] = settings.langfuse_host

def get_langfuse_client():
    langfuse = get_client()
    if langfuse.auth_check():
        logger.info("Langfuse client is authenticated and ready!")
    else:
        logger.warning("Authentication failed. Please check your credentials and host.")
    return langfuse 

def get_langfuse_handler():
    handler = CallbackHandler()
    return handler