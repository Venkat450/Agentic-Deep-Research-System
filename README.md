## Agentic Deep Research System

An **end-to-end, agentic research assistant** that turns an open-ended query into a structured research report and optionally emails the result—using a coordinated set of specialized AI agents and tools.

The system is built around **planning → web research → synthesis → delivery**, with each stage handled by its own agent for transparency, extensibility, and reliability.

---

## What this project solves

- **Manual, ad‑hoc online research**: Instead of jumping between tabs and copying notes, the system orchestrates the full workflow for you.
- **Unstructured findings**: Raw search results are turned into a **structured, Markdown research report (800–1500 words)** with clear sections and an executive summary.
- **Lack of research traceability**: The system keeps an internal research state (plan, executed searches, findings, report status) so steps are not repeated unnecessarily.
- **Delivery friction**: The final report can be **emailed automatically** in a nicely formatted HTML email via SendGrid.

Typical use cases:

- Background research on a new technology or market
- Competitive/feature comparison summaries
- Exploratory research for product ideas or content
- Quickly generating structured briefs for teammates or clients

---

## High-level architecture

At a high level, the system is composed of:

- **Gradio UI** (`app.py`) — web front-end where a user submits a research query and views the resulting report.
- **Research Orchestrator Agent** (`research_agent.py`) — coordinates the full workflow using tools.
- **Domain Agents (Planner / Search / Writer / Email)** (`agents/*.py`) — specialized agents each responsible for a stage of the pipeline.
- **Tool Layer** (`tools/*.py`) — thin wrappers that expose domain agents and side-effectful actions as tools to the orchestrator.
- **Tracing & Runner infrastructure** (`agents` package) — common abstractions like `Agent`, `Runner`, `trace`, `gen_trace_id` to run agents and attach observability.

### Data flow & control flow

1. **User submits query** via the Gradio interface in `app.py`.
2. The **orchestrator** (`research_agent`) runs inside `Runner.run` under a unique `trace_id`.
3. The orchestrator:
   - Calls `planner_tool` to create a **WebSearchPlan** (clarifying questions + search queries).
   - Iterates through the search plan, calling `search_tool` to **summarize web results** per query.
   - Once enough information is collected, calls `writer_tool` to produce:
     - a **short executive summary**,
     - a **Markdown research report**, and
     - **follow-up research questions**.
   - Finally, calls `email_tool` to transform the Markdown into HTML and send it via SendGrid.
4. The **final Markdown report** is returned back to the Gradio UI and displayed to the user (and, if configured, emailed).

---

## Component overview

### 1. UI Layer — `app.py`

- Uses **Gradio** (`gr.Blocks`) to provide a simple web interface:
  - `Textbox` for the research query.
  - `Button` to trigger the workflow.
  - `Markdown` output to display the resulting report.
- Loads environment variables via `python-dotenv`.
- For each request:
  - Generates a `trace_id` with `gen_trace_id`.
  - Wraps the workflow in a `trace("Research Agent Trace", trace_id=trace_id)` context (for observability in the OpenAI traces UI).
  - Runs the top-level `research_agent` with `Runner.run(...)`.

### 2. Research Orchestrator — `research_agent.py`

- Defines top‑level **INSTRUCTIONS** explaining:
  - Available tools (planner, search, writer, email).
  - Recommended step‑by‑step process.
  - Internal research state to track:
    - search plan,
    - executed queries,
    - key findings,
    - report & email completion.
- Configures a single `Agent` instance:
  - `name="research_agent"`
  - `model="gpt-4o-mini"`
  - `tools=[planner_tool, search_tool, writer_tool, email_tool]`

The orchestrator is responsible for deciding **when** and **how often** to call each tool, using the above instructions as a policy.

### 3. Planner Agent — `agents/planner_agent.py`

- Purpose: **Designs the research strategy**.
- Key pieces:
  - Pydantic models:
    - `WebSearchItem` — `{ query: str, reason: str }`
    - `WebSearchPlan` — `searches: list[WebSearchItem]`, `claryfying_questions: list[str]`
  - Instruction set to:
    - generate `CLARYFYING_QUESTIONS` (default: 3),
    - create `HOW_MANY_SEARCHES` search queries (default: 3),
    - explain why each search is useful,
    - not answer the question directly.
- Wrapped as the `planner_tool` tool in `tools/planner_tool.py`.

### 4. Search Agent — `agents/search_agent.py`

- Purpose: **Execute web searches and compress results**.
- Uses:
  - `WebSearchTool` from the `agents` framework with `search_context_size="low"` for concise context.
  - `ModelSettings(tool_choice="required")` to enforce tool usage.
- Instructions:
  - Given a term + 3 clarifying queries, perform web searches.
  - Return a **2–3 paragraph summary** (<300 words) focusing on:
    - answering the clarifying questions,
    - capturing main points and omitting fluff.
- Exposed as `search_tool` in `tools/search_tool.py`.

### 5. Writer Agent — `agents/writter_agent.py`

- Purpose: **Synthesize findings into a full report**.
- Pydantic output model `ReportData` with:
  - `short_summary`: 2–3 sentence executive summary.
  - `markdown_report`: full, structured Markdown report.
  - `follow_up_questions`: list of additional directions to research.
- Report guidelines:
  - Sections such as:
    - Introduction  
    - Background / Context  
    - Key Findings  
    - Analysis  
    - Conclusion
  - Include a **section outline** at the top.
  - Target length: **800–1500 words**.
  - Only synthesize provided research (no fabrication).
- Exposed as `writer_tool` in `tools/writer_tool.py`.

### 6. Email Agent — `agents/email_agent.py`

- Purpose: **Deliver the final report via email**.
- Relies on `sendgrid`:
  - Uses `SENDGRID_API_KEY` from environment variables.
  - Pre‑configured sender/recipient addresses (customize for your environment).
- Exposed function tool:
  - `send_email(subject: str, html_body: str) -> Dict[str, str]`
- Agent instructions:
  - Receive a Markdown report.
  - Convert it into clean **HTML email**.
  - Generate a descriptive subject line.
  - Call `send_email` exactly once.
- Exposed as `email_tool` in `tools/email_tool.py`.

### 7. Common Agent Infrastructure — `agents` package

Although not fully shown here, the `agents` package provides:

- `Agent` — abstraction over LLM + tools + instructions.
- `Runner` — orchestrates async agent execution from `app.py`.
- `trace` / `gen_trace_id` — tracing utilities integrated with OpenAI’s traces UI.
- `WebSearchTool`, `ModelSettings`, `function_tool` — helper types for building tool‑using agents.

---

## Technology stack

- **Language & Runtime**
  - Python **3.12+**

- **LLM / Agent Orchestration**
  - `agents` framework (built on top of:
    - `openai`
    - `autogen-agentchat`, `autogen-core`, `autogen-ext`
    - `langchain`, `langgraph`, `semantic-kernel`, `openai-agents`, etc.)

- **UI**
  - **Gradio** for a simple web UI (`Blocks` + components).

- **Email Delivery**
  - **SendGrid** (`sendgrid` + `python-http-client`) for transactional email.

- **Config & Environment**
  - `python-dotenv` for `.env` loading.

- **Web access / content handling (indirectly via tools)**
  - `requests`, `aiohttp`, `beautifulsoup4`, `readabilipy`, `wikipedia`, etc.

- **Development / packaging**
  - `pyproject.toml` with `uv`-generated `requirements.txt`.

---

## Project structure

High-level layout (user code only):

```text
agentic-deep-research-system/
├─ app.py                  # Gradio UI entrypoint
├─ main.py                 # Simple CLI entrypoint (hello)
├─ research_agent.py       # Top-level orchestrator agent
├─ pyproject.toml          # Project metadata (name, version, python requirement)
├─ requirements.txt        # Locked dependencies (autogenerated by uv)
├─ agents/
│  ├─ planner_agent.py     # Search planning agent and Pydantic plan model
│  ├─ search_agent.py      # Web search + summarization agent
│  ├─ writter_agent.py     # Report synthesis agent (Markdown)
│  └─ email_agent.py       # Email delivery agent + SendGrid integration
└─ tools/
   ├─ planner_tool.py      # Tool wrapper around planner_agent
   ├─ search_tool.py       # Tool wrapper around search_agent
   ├─ writer_tool.py       # Tool wrapper around writter_agent
   └─ email_tool.py        # Tool wrapper around email_agent
```

---

## Architecture diagram

### Logical flow

```text
┌────────────┐      ┌──────────────────────┐      ┌────────────────────────┐
│   User     │      │      app.py          │      │    research_agent      │
│ (browser)  │──▶──▶│ Gradio UI (Blocks)   │──▶──▶│  Orchestrator Agent    │
└────────────┘      └──────────────────────┘      └──────────┬─────────────┘
                                                             │
                                                             │ uses tools
                                                             ▼
                       ┌─────────────────────────────────────────────────────────┐
                       │                        Tools                            │
                       │                                                         │
                       │  planner_tool   search_tool   writer_tool   email_tool  │
                       └─────────┬──────────┬─────────────┬───────────┬──────────┘
                                 │          │             │           │
                                 ▼          ▼             ▼           ▼
                         ┌────────────┐ ┌───────────┐ ┌──────────┐ ┌───────────┐
                         │planner_    │ │search_    │ │writter_  │ │email_     │
                         │agent       │ │agent      │ │agent     │ │agent      │
                         └────────────┘ └───────────┘ └──────────┘ └───────────┘
                                 │          │             │           │
                                 ▼          ▼             ▼           ▼
                          Search plan   Web summaries   Markdown   Sent email
                                                        report
```

### Sequence (simplified)

1. User submits query in Gradio UI.
2. `Runner.run(research_agent, query)` executes inside a trace context.
3. `research_agent`:
   - Calls `planner_tool` → receives `WebSearchPlan`.
   - Iterates `plan.searches`, calling `search_tool` for each.
   - Aggregates summaries → calls `writer_tool` → gets `ReportData`.
   - Optionally calls `email_tool` → sends HTML email.
4. Final Markdown report is rendered back in the Gradio interface.

---

## Setup & installation

### 1. Prerequisites

- **Python**: 3.12 or newer
- A **virtual environment** (recommended)
- **SendGrid account & API key** (for email)
- **OpenAI (or compatible) credentials** and any other provider keys required by your `agents` stack.

### 2. Clone the repository

```bash
git clone <your-repo-url>.git
cd agentic-deep-research-system
```

### 3. Create and activate a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows PowerShell
```

### 4. Install dependencies

Using `pip` with the pinned lockfile:

```bash
pip install -r requirements.txt
```

Alternatively, if you are using `uv`, you can rely on `pyproject.toml` and the existing lock:

```bash
uv sync
```

---

## Configuration

Create a `.env` file in the project root (same directory as `app.py`) and set:

```bash
OPENAI_API_KEY=sk-...
SENDGRID_API_KEY=...
```

You may also want to configure:

- **Sender / recipient emails** in `agents/email_agent.py`:
  - `from_email = Email("your-verified-sender@example.com")`
  - `to_email = To("recipient@example.com")`
- Any agent‑framework specific environment variables used by `agents` (e.g. other provider keys).

`app.py` calls `load_dotenv(override=True)` so environment variables from `.env` are loaded on startup.

---

## Running the application

### Gradio web UI (recommended)

From the project root:

```bash
python app.py
```

This will:

- Start a Gradio app.
- Open the UI in your browser (`ui.launch(inbrowser=True)`).
- Allow you to enter a research topic and run the full agentic pipeline.

### Simple CLI test

There is also a small `main.py` that you can run to verify the environment is working:

```bash
python main.py
```

This currently prints a simple greeting and can be extended for CLI workflows.

---

## Customization & extension

- **Change models**: Update the `model` argument in each agent (`research_agent`, `planner_agent`, `search_agent`, `writter_agent`, `email_agent`) to target different model families or sizes.
- **Tune the research plan**:
  - Adjust `HOW_MANY_SEARCHES` and `CLARYFYING_QUESTIONS` in `agents/planner_agent.py`.
  - Modify the instructions to fit your domain (e.g., finance, medical, legal).
- **Modify the report format**:
  - Edit the instructions in `agents/writter_agent.py` to change sections, tone, or length.
- **Extend tools**:
  - Add new agent/tool pairs under `agents/` and `tools/` (e.g., citation extraction, PDF export, database logging).
- **Change email behavior**:
  - Alter HTML template or add CC/BCC logic inside `agents/email_agent.py`.

---

## Notes & limitations

- **External services**: Success depends on:
  - Valid API keys (OpenAI, SendGrid, and any others used by the underlying agent stack).
  - Network access for web search tools.
- **Content quality**: While the pipeline encourages structured, grounded outputs, LLM responses may occasionally:
  - Miss niche sources,
  - Over‑ or under‑summarize,
  - Require human review for high‑stakes decisions.
- **Production hardening**: For production use, consider:
  - Robust error handling & retries in tools,
  - Rate‑limit management,
  - Observability around traces and tool calls,
  - Authentication in front of the Gradio UI.

---

## License

Add your chosen license information here (e.g., MIT, Apache‑2.0).

