from langchain_mcp_adapters.client import MultiServerMCPClient

async def get_mcp_tools():
    """Connects to port 8001 and translates the tools for LangChain."""
    client = MultiServerMCPClient({
        "analyst_mcp": {
            "url": "http://127.0.0.1:8001/sse",
            "transport": "sse",
        }
    })
    
    return await client.get_tools()
