CODEX PROMPT — BUILD MY LANGGRAPH LEARNING PROJECT

You are helping me build one long-running learning project. The goal is NOT to create a production-grade enterprise application immediately. The goal is to learn how backend engineering, LangGraph, PostgreSQL, FastAPI, React, and later AI/RAG concepts fit together by progressively extending one understandable codebase.

PROJECT NAME
AI Research Workspace

TECH STACK
- Backend: Python + FastAPI
- Workflow/AI: LangGraph + LangChain
- Database: PostgreSQL
- Frontend: React
- ORM/database access: use a simple, well-understood approach (SQLAlchemy is fine, but keep the abstraction light)
- Testing: pytest
- Package/dependency management: use a simple modern Python setup
- Do NOT add Kubernetes, Redis, Kafka, microservices, Celery, event buses, complex auth, vector databases, or other infrastructure yet.

IMPORTANT LEARNING RULE
Every implementation must teach me what is happening. Prefer simple explicit code over clever abstractions.

I already understand the basic LangChain concepts:
- PromptTemplate
- LLM
- structured output
- LCEL
- document loaders
- text splitters
- embeddings
- vector databases
- retrieval/RAG at a basic level

Now I want to deeply understand LangGraph by building a project where LangGraph is genuinely useful.

CORE PRODUCT
Build an AI Research Workspace.

A user can:
1. Create/select a project.
2. Ask a research question.
3. Create a research session.
4. See the LangGraph workflow execute.
5. Receive a structured final answer.
6. See the conversation/history stored in PostgreSQL.
7. Store simple documents/notes against a project.

The project must be designed so we can later add:
- RAG over project documents
- web search tool
- other tools
- human approval
- retries
- conditional routing
- loops
- streaming
- LangSmith tracing
- evaluation
- authentication
- background jobs
- better React UI
without rebuilding the whole application.

INITIAL LANGGRAPH WORKFLOW

Start with this simple graph:

START
  ↓
classify_question
  ↓
research
  ↓
generate_answer
  ↓
validate_answer
  ↓
END

Use a typed state, for example:

ResearchState:
- session_id
- project_id
- question
- category
- research_notes
- answer
- validation_result
- error

Each node should be a small Python function.

The LLM should be instantiated separately and used inside the relevant nodes.

Do NOT hide LangGraph behind a large framework or custom abstraction.

AFTER THE SIMPLE VERSION WORKS

We will progressively make the graph more useful:

Version 2:
classify_question
  ↓
conditional route
  ├── simple_question → direct_answer
  └── research_question → research → generate_answer

Version 3:
Add a PostgreSQL-backed project/document lookup node.

Version 4:
Add RAG using the existing documents table.

Version 5:
Add a search tool.

Version 6:
Add validation and a retry loop.

Version 7:
Add human approval for selected actions.

Version 8:
Add streaming and LangSmith tracing.

Do NOT implement these future versions now. Only structure the code so they can be added cleanly.

BACKEND API

Start with simple REST endpoints:

POST   /projects
GET    /projects
GET    /projects/{project_id}

POST   /projects/{project_id}/sessions
GET    /sessions/{session_id}

POST   /sessions/{session_id}/messages

POST   /sessions/{session_id}/research

GET    /projects/{project_id}/documents
POST   /projects/{project_id}/documents

Keep endpoints thin:
API layer → service/use-case layer → LangGraph/database.

Do not create excessive layers.

DATABASE

I will provide schema.sql and seed.sql.

Use these tables initially:
- users
- projects
- research_sessions
- messages
- documents

Do not create extra tables unless genuinely required.

FRONTEND

Create a simple React UI:
- project list
- project detail
- research question input
- answer display
- session/history display
- simple document list/add form

No fancy design system.

I care more about understanding API calls, state, data flow and React/backend integration.

FOLDER STRUCTURE

Use something close to:

backend/
  app/
    main.py
    config.py
    db/
    models/
    schemas/
    api/
    services/
    graph/
      state.py
      nodes.py
      graph.py
  tests/
  requirements/dependency file

frontend/
  src/
    components/
    pages/
    api/
    App.jsx

sql/
  schema.sql
  seed.sql

README.md

Keep the structure understandable. Do not create folders just for the sake of architecture.

LANGGRAPH VISUALIZATION

Add a small development utility that exports the compiled LangGraph as PNG.

Use:

from IPython.display import Image, display

display(Image(app.get_graph().draw_mermaid_png()))

For normal Python/VS Code execution, also provide a way to save the PNG bytes:

png = app.get_graph().draw_mermaid_png()
with open("graph.png", "wb") as f:
    f.write(png)

Do not depend on Jupyter for the application itself.

ERROR HANDLING

Keep it simple:
- validate API inputs
- handle database errors
- handle LLM failures
- store session status
- return useful HTTP errors

Do not build a huge exception framework.

TESTING

Add basic tests for:
- health endpoint
- project creation/listing
- session creation
- LangGraph node behavior where practical
- one end-to-end research flow with the LLM mocked

IMPORTANT CODING STYLE

- Python type hints
- Pydantic models
- clear function names
- small functions
- comments only where they explain WHY
- no unnecessary design patterns
- no premature optimization
- no microservices

MOST IMPORTANT LEARNING REQUIREMENT

After implementing each feature, explain:
1. What files were added/changed.
2. What each important component does.
3. How data flows through the system.
4. Why we chose LangGraph for this part.
5. What would become difficult if we implemented the same workflow only with a normal LangChain chain.
6. Give me a small exercise to modify the code myself.

Do NOT dump the entire project explanation at once.

BUILDING STRATEGY

Build in small milestones.

Milestone 1:
- FastAPI app
- PostgreSQL connection
- project CRUD
- React project page
- basic research session model
- basic LangGraph: START → classify → research → answer → END
- LLM integration
- graph visualization

STOP after Milestone 1 and explain it.

Wait for me to say "next" before implementing Milestone 2.

The objective is for me to understand the system, not merely receive generated code.
