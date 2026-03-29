from mcp.server.fastmcp import FastMCP
from src.core.logger import get_logger
import re

logger = get_logger(__name__)

# Initialize the Server
mcp = FastMCP("Analyst-MCP")

@mcp.tool()
def calculator(expression: str) -> str:
    """Evaluate mathematical operations safely."""

    try:
        if not re.match(r'^[0-9\+\-\*\/\.\(\)\s]+$', expression):
            return "Error: Invalid characters in mathematical expression. Only numbers and basic operators allowed."

        result = eval(expression, {"__builtins__": None}, {})
        return str(round(result, 4))
    except Exception as e:
        return f"Error computing expression: {str(e)}"


if __name__ == "__main__":
    logger.info("Starting FastMCP Server on port 8001...")
    mcp.settings.port = 8001
    mcp.run(transport="sse")
