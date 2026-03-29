from src.worker.worker_registry import create_worker_agent
from src.core.config import settings
system_prompt = settings.prompts_yaml.get("orchestration", {}).get("finalizer", "Make the final response")


finalizer_node = create_worker_agent(
    system_prompt=system_prompt,
    tool_names=[]  
)