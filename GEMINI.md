# Data Analyst Agent - Implementation Plan

## Goal Description
Build an enterprise-grade **Data Analyst Agent** based on the 4-Layer Architecture and the 5-Phase implementation strategy outlined in the Challenge 1 spec. The agent will specialize in executing SQL queries, generating charts, and maintaining conversation state. 

**Key Architectural Decision**: We will use the **Q2: Orchestration Pattern** managed by the industry-standard **LangGraph** orchestrator. This pattern ensures a reliable, sequential workflow (e.g., Extract Data → Calculate → Generate Chart → Report) where a central Supervisor node coordinates domain-specific sub-agents or tools. We will also integrate **Mem0** for long-term memory and power the system via the **Groq API** for high-speed reasoning.

## Tech Stack
- **Orchestrator**: LangGraph (Implementing Q2 Orchestration Pattern)
- **Memory**: Mem0 (For tracking user sessions and historical preferences)
- **LLM API**: Groq (Fast inference)
- **Governance**: Guardrails AI / NeMo-Guardrails + Langfuse
- **Tools**: SQLTool (via SQLAlchemy), ChartTool (via Plotly)

## Proposed Project Structure
```text
agentic-ai-weaction/
├── src/
│   ├── main.py                 # FastAPI application
│   ├── agent/                  # LAYER 2+3: AGENT CORE
│   │   ├── graph.py            # LangGraph state & supervisor node (Q2 Orchestrator)
│   │   ├── llm_client.py       # Async Client for Groq API
│   │   └── memory.py           # Mem0 Integration
│   ├── tools/                  # LAYER 3: TOOL LAYER
│   │   ├── base.py             # Tool base class
│   │   ├── sql_tool.py         # SQLAlchemy query execution
│   │   ├── chart_tool.py       # Plotly chart generation
│   │   ├── rag_tool.py         # RAG tool (reused from previous project)
│   │   └── registry.py         # Tool discovery logic
│   ├── governance/             # LAYER 0: GOVERNANCE
│   │   ├── guardrails.py       # Input/Output validation policies
│   │   ├── hitl.py             # Human-in-the-Loop checkpoints
│   │   └── budget.py           # Cost control logic
│   ├── perception/             # LAYER 1: PERCEPTION
│   │   ├── processor.py        # Pydantic input models & sanitization
│   │   └── env_monitor.py      # Environment state tracking
│   ├── mcp/                    # LAYER 3: MCP SERVER
│   │   └── server.py           # FastMCP server
│   ├── api/                    # API ENDPOINTS
│   │   ├── routes.py           # POST /agent/query
│   │   └── schemas.py          # Request/Response Data Transfer Objects
│   └── core/                   # SHARED
│       ├── config.py           # Pydantic BaseSettings
│       └── logger.py           # Langfuse structured logging
├── config/
│   └── settings.yaml
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── eval/                       # LAYER 0: EVALUATION
│   └── test_cases.json
├── requirements.txt            
├── README.md                   
└── .env
```

## Implementation Phases

### P1: Foundation — Basic Agent Loop (Layer 3)
**Layer:** Action — Build the simplest agent loop.  
**Required Output:** An agent capable of receiving a question → calling 1 tool → returning a result.  
**Prerequisites:** Familiarity with vLLM + API (Week 1) and RAG pipeline (Week 2).  
**Tasks:**
- **Build Basic Agent Loop:** Implement a `while` loop (or basic graph node) that queries the LLM, checks if a text response or tool call is required, executes the tool, and continues.
- **Implement First Tool:** Reuse `rag_search` from Week 2 for document retrieval.
- **Basic Tool Error Handling:** Enclose tool execution in `try/except` blocks (catching `TimeoutError` and generic `Exception`) to return error statements, allowing the LLM to decide whether to retry or fallback.
- **Structured JSON Output:** Force the LLM to return `{"tool": "tool_name", "reasoning": "..."}` via the System Prompt.

**P1 Checkpoint:** `POST /agent/query` → agent calls RAG → returns the answer + tool call trace.

### P2: Perception — Adding Tools (Layer 1 + Layer 3)
**Layer:** Perception + Action — Expand tools to give the agent broader observation capabilities.  
**Required Output:** Agent can utilize 2-4 tools and correctly select the appropriate one.  
**Prerequisites:** Completed P1.  
**Tasks:**
- **Add New Tools:** Add at least 2 tools (e.g., `calculator` and `get_current_time`).
- **Standard Tool Schema:** Provide `name`, `description` (when to use/not use), `args`, and `returns` for the LLM.
- **Tool Registry:** Define a registry object so the LLM logically routes to the correct execution module.
- **Simple Router Logic:** Let the LLM route requests based on tool descriptions.

**P2 Checkpoint:** Agent correctly selects the required tool based on the user's question (e.g., RAG for legal, Calculator for math).

### P3: Cognition — Reasoning, Planning & Memory (Layer 2)
**Layer:** Cognition — Build the artificial "Brain": reasoning, planning, and memory.  
**Required Output:** Agent can reason, execute multi-step plans, and remember conversation context.  
**Prerequisites:** Completed P2.  
**Tasks:**
- **Planning Strategy:** Adopt one of three architectures: Chain-of-Thought (CoT), ReAct, or Plan-and-Execute. *Note: As specified, we will implement this via LangGraph using the Q2 Orchestration pattern.*
- **Memory Implementation:**
  - **Short-term:** Maintain the `user_messages/assistant/tool` role history per session.
  - **Long-term:** Summarize sessions and store them into a VectorDB/Mem0 upon conclusion.
  - Apply Context Compression when memory fills up.
- **Self-correction / Retry:** If a tool call fails, implement `exponential backoff` retries before querying the user or failing gracefully.

**P3 Checkpoint:** Agent handles multi-step tasks (e.g., "Calculate refund for order #12345"), retaining context from the beginning of the conversation.

### P4: Action Advanced — MCP, Multi-Agent, Sophisticated Tools (Layer 3)
**Layer:** Action — Upgrade tools and the execution engine.  
**Required Output:** Agent can leverage the Model Context Protocol (MCP) and collaborate with other agents.  
**Prerequisites:** Completed P3.  
**Tasks:**
- **MCP Server (FastMCP):** Expose and publish tools using the MCP protocol.
- **Multi-Agent Collaboration:** Utilize the **Q2 Orchestrator** to coordinate specialized Sub-Agents (e.g., Research Agent, Writer Agent).
- **Parallel Tool Calls:** Execute multiple independent tools simultaneously to reduce latency by 50%.
- **Advanced Error Handling:** Implement Circuit Breakers, Per-tool timeouts, and Fallback chains.

**P4 Checkpoint:** Agent exposes tools via MCP. Multi-agent aggregate communication is established.

### P5: Governance — Safety, HITL & Evaluation (Layer 0)
**Layer:** Governance — Ensure the agent is safe, reliable, and measurable.  
**Required Output:** Agent has guardrails, human checkpoints, and evaluation metrics.  
**Prerequisites:** Completed P4.  
**Tasks:**
- **Guardrails:** Filter Input to prevent Prompt Injection and secure Output against PII leaks while validating JSON formats.
- **HITL Checkpoints (Human-in-the-Loop):** Request user approval before executing sensitive operations (payments, emails) or expensive tool calls.
- **Evaluation Metrics:** Track Task Completion Rate, Tool Call Accuracy, Latency, and Cost.
- **Test Cases:** Ensure a minimum of 10 Test Cases (5 simple, 3 medium, 2 complex).

**P5 Checkpoint:** Evaluation scripts run successfully, Guardrails are active, and HITL is configured.

## Verification Plan
### Automated Tests
- Create a `test_cases.json` containing at least 10 realistic Analyst scenarios (e.g., "Show me the top 5 users by revenue", "Plot sales over the last 30 days").
- Run RAGAS evaluation scripts to score the Agent's reasoning path and answer relevance.
- Ensure all Langfuse traces correctly log the tool-calling chains.

### Manual Verification
1. Run `docker-compose up` to boot the full stack.
2. Hit the `POST /agent/query` API endpoint locally with an intentionally malformed question to test the Guardrails.
3. Verify Mem0 tracks the conversation state across multiple API calls.
