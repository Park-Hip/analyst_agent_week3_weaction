# The Ultimate MCP ↔ LangGraph Integration Bible

This document is your definitive mental map for integrating the **Model Context Protocol (MCP)** with your **LangGraph Orchestrator**. 

## Concept: Why are we doing this?
Right now, your Agent works like a chef who grows all their own vegetables in their own backyard. It works, but it doesn't scale.
MCP changes this so your Agent acts like a Master Chef who calls delivery services. The tools (vegetables) are hosted elsewhere (MCP Servers), and the Agent exactly knows *how* to order them (MCP Client).
This makes your AI architecture **Language Agnostic** and **Decoupled**. 

---

## The Architecture Map

### 1. The MCP Server (The Bakery)
The server physically holds the Python logic for your tools. It does not know LangGraph exists. It does not know what an LLM is. It just exposes an HTTP/WebSocket/Stdio interface.
**Tech Stack:** `fastmcp`
**Protocol:** Server-Sent Events (SSE) on Port 8001.

### 2. The MCP Protocol (The Telephone Line)
A strict JSON-RPC standard that dictates exactly how the Client asks the Server: *"Hey, what tools do you have?"* and *"Hey, execute this tool with these arguments!"*

### 3. The LangChain Adapter (The Translator)
Because LangGraph expects tools to look like `langchain_core.tools.BaseTool` objects, we use an adapter to scan the MCP Server, download the JSON-RPC schemas, and magically convert them into native LangChain Tool objects!
**Tech Stack:** `langchain-mcp-adapters`

### 4. LangGraph (The Master Chef)
Takes those translated tools, binds them to Groq (`llm.bind_tools(tools)`), and routes requests just like it did in Phase 3.

---

## MCP Transports: How do they talk?

The "Transport" is the physical vehicle the Client and Server use to exchange JSON-RPC packets. MCP currently supports two main transports:

### 1. `stdio` (Standard Input/Output)
- **How it works:** The Client literally spawns `python server.py` as a hidden background terminal process. It sends messages by "typing" directly into the hidden terminal's input stream.
- **When to use it:** When your Client and Server live on the exact same machine. It is 100% secure (no open ports), extremely fast, and requires zero networking. Programs like Claude Desktop rely almost entirely on `stdio`.

### 2. `sse` (Server-Sent Events over HTTP)
- **How it works:** The Server runs as a networked Web API (like our Port 8001 server).
- **Why not standard REST/HTTPS?** Standard APIs are "Stateless" (`Request -> Wait -> Response -> Close`). Sometimes, AI tools take *minutes* to execute (like a huge SQL query). If you used normal REST, the connection would time out while waiting! 
- **Why SSE saves the day:** SSE keeps a permanent, one-way "firehose" connection permanently open from the Server to the Client. The server can stream live progress updates or massive JSON tool results without the connection ever closing. Meanwhile, the Client sends tool commands to the server via standard, instantaneous HTTP POST requests to a separate `/messages` endpoint.
- **When to use it:** Enterprise Distributed Microservices. When LangGraph runs in an AWS cluster in Tokyo, and your FastMCP tools run on a secure database cluster in London, SSE bridges them flawlessly securely over the internet.

---

## Implementation Checklist & File Map

To complete the LangGraph ↔ MCP integration, you will build/modify exactly **4 files**:

### 1. `src/mcp/server.py` (Done!)
- **Purpose:** Host the `calculator` (and eventually `sql_tool`).
- **Senior Check:** Runs via `python -m src.mcp.server`, exposing `/sse` on `127.0.0.1:8001`.

### 2. `src/mcp/client.py` (Build Next)
- **Purpose:** A new helper file dedicated solely to creating the bridge.
- **Pattern:** 
  ```python
  import asyncio
  from langchain_mcp_adapters.client import MultiServerMCPClient

  async def get_mcp_tools():
      """Connects to port 8001 and translates the tools for LangChain."""
      client = MultiServerMCPClient()
      await client.connect_to_sse(url="http://127.0.0.1:8001/sse")
      return client.get_tools()
  ```

### 3. `src/worker/worker_registry.py` (To Modify)
- **Purpose:** Inject the remote tools into your worker nodes.
- **Action:** Instead of hardcoding `[calculator_tool, sql_tool]`, you will `await get_mcp_tools()` and bind the returned list to your LLM!

### 4. `src/agent/agent_runner.py` or Node Executions (To Modify)
- **Purpose:** Handling asynchronous startup.
- **Action:** Because connecting to a remote MCP server requires HTTP handshakes (`await connect_to_sse`), you must ensure your LangGraph configuration loads these tools asynchronously *before* the first `ainvoke` runs.

---

## Senior Engineering Rules for MCP
1. **Never import `calculator` directly:** Once a tool is in `mcp/server.py`, you are strictly forbidden from `from src.mcp.server import calculator` anywhere in LangGraph. You MUST fetch it over the network using the Adapter.
2. **Keep the Server Running:** The Client cannot fetch schemas if the server is dead. Always run the `FastMCP` server in a separate terminal before starting your FastAPI `uvicorn` server!
3. **Async Everything:** Network calls fail. By using `MultiServerMCPClient()`, ensure your `try/except` blocks are sturdy.
