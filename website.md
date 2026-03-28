# Bài Tập Week 3 - Challenge 1: ACTION to Fresher AI Engineer
**AGENTIC AI — Build & Evaluate Your First AI Agent**

This document summarizes the requirements, architecture, implementation phases, and industrial practices for the challenge based on the blog instructions.

## 1. Kiến Trúc Tổng Quát: 4-Layer Architecture
Tất cả hệ thống Agentic AI trong challenge này đều dựa trên 4 layer:
- **Layer 0: GOVERNANCE 🛡️ (Giám sát & An toàn)**
  - Giám sát và kiểm soát mọi hoạt động của agent.
  - Bao gồm: Guardrails (Input/Output validation), HITL Checkpoints (Human-in-the-loop), Security, Budget Control (chống spam API).
- **Layer 1: PERCEPTION 🔍 (Nhận thông tin & Xử lý input)**
  - Thu thập và xử lý đầu vào của user, theo dõi môi trường.
  - Bao gồm: Input Processor (validate/extract data), Environment Monitor (check status hệ thống).
- **Layer 2: COGNITION 🧠 (Suy luận, Lập kế hoạch & Ghi nhớ)**
  - "Bộ não" đưa ra các quyết định hành động.
  - Bao gồm: Reasoning Engine, Planning Module (CoT/ReAct/Plan-and-Execute), Memory System (ngắn hạn/dài hạn).
- **Layer 3: ACTION ⚡ (Thực thi & Quan sát kết quả)**
  - "Tay & Chân" để thực thi tool và lấy quan sát.
  - Bao gồm: Tool Library, Execution Engine, Result Parser.

## 2. 5 Pha Triển Khai (IMPLEMENTATION PHASES P1 → P5)

### P1: Foundation — Agent Loop cơ bản (Layer 3)
- **Mục tiêu**: Agent nhận câu hỏi → lập luận → gọi 1 tool → trả kết quả.
- **Yêu cầu**: 
  - Vòng lặp `while/for` xử lý quyết định LLM và tool execution.
  - Tool RAG cơ bản (tra cứu tài liệu).
  - Bắt lỗi tool cơ bản (`TimeoutError`, `Exception`) để LLM tự quyết định retry hoặc abort.
  - **Output bắt buộc**: Agent trả về schema Structured JSON (tool_name, reasoning).

### P2: Perception — Thêm Tools (Layer 1 + Layer 3)
- **Mục tiêu**: Mở rộng tools (>= 2 tools mới, vd: Calculator, Get Current Time).
- **Industrial Practice**: 
  - Tool schema phải chuẩn: `name`, `description` (ghi rõ khi nào dùng/không nên dùng), `args`, `returns`.
  - Có file `registry.py` để quản lý các Tool Object.
  - LLM đóng vai trò Router để chọn tool chính xác.

### P3: Cognition — Reasoning, Planning & Memory (Layer 2)
- **Mục tiêu**: Lập kế hoạch nhiều bước (multi-step), ghi nhớ context trò chuyện.
- **Industrial Practice**:
  - Chọn 1 Planning Strategy: _Chain-of-Thought (CoT)_, _ReAct (Reason, Act, Observe)_, hoặc _Plan-and-Execute_.
  - **Memory (Bắt buộc - Ngắn hạn)**: Duy trì danh sách `messages` role user/assistant/tool theo session.
  - Cải tiến Context (Compression): Summarization, drop filler content.
  - Có Retry / Self-Correction với **exponential backoff**.

### P4: Action Advanced — MCP, Multi-Agent (Layer 3)
- **Mục tiêu**: (Nâng cao) Giao tiếp bằng chuẩn Model Context Protocol (MCP) như FastMCP. Agent có thể kết nối tools bên ngoài hoặc làm việc với agent khác.

### P5: Governance — Safety, HITL & Evaluation (Layer 0)
- **Mục tiêu**: Đảm bảo an toàn, bảo mật và tạo bộ metrics đánh giá.
- **Yêu cầu**:
  - **Guardrails**: Lọc Input (chống injection) và Output (ẩn PII, data sensitive).
  - **HITL Checkpoints**: Chặn và xin phép user trước những hành động nhạy cảm (thanh toán, email) hoặc cost cao.
  - **Evaluation (RAGAS/Langfuse)**: Tối thiểu 10 test cases (5 dễ 1 tool, 3 vừa 2-3 tools, 2 phức tạp full workflow). Benchmark yêu cầu > 85% Task Completion Rate & Tool Call Accuracy. Latency < 5s (P95).

## 3. Quản Lý Thư Mục (Folder Structure) Theo Chuẩn
Dự án phải tuân theo cấu trúc phân tầng rõ rệt:
```
src/
 ├── main.py (FastAPI app + config)
 ├── agent/ (LAYER 2+3: core.py, planner.py, memory.py, llm_client.py)
 ├── tools/ (LAYER 3: base.py, registry.py, rag_tool.py...)
 ├── governance/ (LAYER 0: guardrails.py, hitl.py)
 ├── perception/ (LAYER 1: input_processor.py)
 ├── mcp/ (LAYER 3)
 ├── api/ (routes, schemas)
 └── core/ (config, logger)
```

## 4. Output Submission Yêu Cầu
- 1 repository GitHub Public có code đầy đủ.
- File `README.md` bao gồm:
  - Sơ đồ 4-Layer.
  - Tech stack & reasons.
  - 3 bước setup (`docker-compose up`, v.v.).
  - Báo cáo tiến độ 5 pha và Evaluation Results.
- Thư mục `eval/` chứa bộ test cases và kết quả JSON.
- Thư mục `docs/screenshots/` chứa ảnh báo cáo trace Langfuse, guardrails.
- Video Demo 5 phút trên YouTube.
