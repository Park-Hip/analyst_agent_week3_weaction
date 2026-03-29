from src.worker.worker_registry import create_worker_agent
from src.core.config import settings

from src.tools.calculator_tool import calculator_tool

system_prompt = settings.prompts_yaml.get("orchestration", {}).get(
    "calculator", 
    "You are an expert mathematical assistant. Use the calculator tool to answer math questions."
)

CALCULATOR_TOOLS = ["calculator"]

calculator_node = create_worker_agent(
    system_prompt=system_prompt,
    tool_names=CALCULATOR_TOOLS
)