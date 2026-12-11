# AI Research Workspace — Build Guide

This document explains what has been built in this project, why the pieces exist, how a request travels through the system, and how to run and extend it.

The project is intentionally a learning application. It demonstrates how a React frontend, FastAPI backend, PostgreSQL database, LangGraph workflow, and hosted LLM fit together without introducing unnecessary infrastructure.

## 1. What the application does

The application is an AI Research Workspace.

A user can:

1. Select a research project.
2. Enter a research question.
3. Create a research session.
4. Run a LangGraph workflow for that question.
5. See the generated answer in the React UI.
6. Store the question and answer in PostgreSQL.
7. Store documents against a project for future RAG work.
8. Log every LLM call made by the workflow.

The current version is Milestone 1. Documents are stored, but they are not yet used as retrieval context. Search, RAG, retries, human approval, streaming, authentication, and background jobs are intentionally future milestones.

## 2. Technology stack

### Backend

- Python 3.12
- FastAPI for HTTP endpoints
- Uvicorn as the local ASGI server
- SQLAlchemy 2 for database access
- Psycopg 3 for PostgreSQL connectivity
- Pydantic and pydantic-settings for validation and configuration

### AI workflow

- LangGraph for the stateful workflow
- LangChain Core interfaces for model interaction
- LangChain Groq integration for the hosted model
- Groq as the current LLM provider
- Ollama and OpenAI support remain available through the provider switch

### Frontend

- React 18
- Vite 4
- `react-markdown` for rendering model-generated Markdown
- `remark-gfm` for GitHub-style tables, lists, and other Markdown extensions

### Database

- PostgreSQL
- Database name: `postgres`
- Application schema: `prja`

### Testing

- pytest
- FastAPI TestClient
- SQLite in-memory database for API tests
- Fake LLM responses for node tests

## 3. Repository structure

```text
.
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── api.py
│   │   ├── services.py
│   │   └── graph/
│   │       ├── state.py
│   │       ├── nodes.py
│   │       ├── graph.py
│   │       └── logging.py
│   ├── tests/
│   │   ├── test_api.py
│   │   └── test_nodes.py
│   └── export_graph.py
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   └── style.css
│   ├── index.html
│   ├── package.json
│   └── package-lock.json
├── schema.sql
├── seed.sql
├── logging.sql
├── requirements.txt
├── README.md
└── BUILD_GUIDE.md
```

There is also an original top-level `main.py` prototype. The actual application entry point is now `backend/app/main.py`. The old file is useful as a small early LangGraph experiment, but it is not used by the FastAPI application.

## 4. Configuration and environment variables

The root `.env` file contains secrets and runtime settings. It should not be committed to source control.

The important settings are:

```env
DATABASE_URL=postgresql+psycopg://postgres:postpgadmin@localhost:5432/postgres
DATABASE_SCHEMA=prja

LLM_PROVIDER=groq
LLM_MODEL=llama-3.1-8b-instant
LLM_MAX_TOKENS=1000

GROQ_API_KEY=your_groq_key
```

The current configuration loader reads the root `.env` using an absolute path derived from `config.py`. This is important because the backend is normally started from the `backend` directory, while `.env` is stored in the project root.

`LLM_MAX_TOKENS=1000` limits the maximum generated output for each model call. The setting is passed as `max_tokens` to Groq and OpenAI, and as `num_predict` to Ollama.

Supported providers in the code are:

```env
LLM_PROVIDER=groq
LLM_PROVIDER=openai
LLM_PROVIDER=ollama
```

## 5. Database design

The application uses the `prja` schema inside the PostgreSQL database named `postgres`.

### Existing application tables

#### `users`

Stores users. Authentication is not implemented yet, so the API currently uses a default `user_id` value for project creation.

#### `projects`

Stores research projects.

Important columns:

- `id`
- `user_id`
- `name`
- `description`
- `created_at`

#### `research_sessions`

Stores each research question and its final state.

Important columns:

- `id`
- `project_id`
- `question`
- `status`
- `final_answer`
- `created_at`

The status changes during execution:

```text
created → running → completed
                    └→ failed
```

#### `messages`

Stores conversation messages for a session.

The current implementation stores:

- the user's question as a `user` message
- the final model answer as an `assistant` message

#### `documents`

Stores project documents or notes.

Documents are currently CRUD-ready for storage and listing. They are not yet passed into the LangGraph workflow. That is the foundation for a future RAG milestone.

### LLM request logging table

The separate [logging.sql](logging.sql) migration creates `prja.llm_requests`.

It records one row for each LLM call made by the graph:

- `classify_question`
- `research`
- `generate_answer`

The table stores:

- `session_id`
- graph `node`
- provider
- model
- prompt
- response
- status: `started`, `completed`, or `failed`
- error text when a request fails
- start and completion timestamps
- duration in milliseconds

Run it once with:

```powershell
psql -U postgres -d postgres -f logging.sql
```

To inspect recent requests:

```sql
SET search_path TO prja, public;

SELECT id, session_id, node, provider, model,
       status, duration_ms, started_at
FROM llm_requests
ORDER BY id DESC;
```

The logger stores prompts and responses, so treat this table as application data. Do not log secrets or sensitive information in prompts unless that is intentional.

## 6. Database schema handling

Both [schema.sql](schema.sql) and [seed.sql](seed.sql) set the PostgreSQL search path to the application schema:

```sql
SET search_path TO prja, public;
```

The SQLAlchemy engine does the same for every database connection in [db.py](backend/app/db.py):

```python
connect_args={"options": "-csearch_path=prja,public"}
```

This is why SQLAlchemy can refer to `projects` instead of writing `prja.projects` in every query.

## 7. Backend request flow

The main request flow is:

```text
React form
   ↓
POST /projects/{project_id}/sessions
   ↓
Create research_sessions row
Create user messages row
   ↓
POST /sessions/{session_id}/research
   ↓
Mark session as running
   ↓
Invoke LangGraph
   ↓
Store final answer and assistant message
   ↓
Return answer to React
```

The API layer is intentionally thin. It validates input, checks resources, and delegates the workflow to the service layer.

## 8. API endpoints

### Health

```http
GET /health
```

Returns:

```json
{"status": "ok"}
```

### Projects

```http
POST /projects
GET  /projects
GET  /projects/{project_id}
```

Example project creation:

```json
{
  "name": "AI Research",
  "description": "Experiments with LangGraph and RAG",
  "user_id": 1
}
```

### Sessions

```http
POST /projects/{project_id}/sessions
GET  /sessions/{session_id}
POST /sessions/{session_id}/research
```

Creating a session stores the user's question. Starting research runs the graph and stores the answer.

### Documents

```http
GET  /projects/{project_id}/documents
POST /projects/{project_id}/documents
```

Example document:

```json
{
  "title": "FastAPI Notes",
  "content": "FastAPI is a Python web framework...",
  "source": "personal notes"
}
```

## 9. LangGraph workflow

The workflow is defined in [graph.py](backend/app/graph/graph.py).

Current graph:

```text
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
```

### Typed state

[state.py](backend/app/graph/state.py) defines the shared state:

```python
class ResearchState(TypedDict, total=False):
    session_id: int
    project_id: int
    question: str
    category: str
    research_notes: str
    answer: str
    validation_result: str
    error: str
```

Each node receives the state and returns only the fields it updates. LangGraph merges those updates as the graph progresses.

### `classify_question`

Asks the model to classify the question as `simple` or `research`.

The category is stored in graph state, but the current Milestone 1 graph does not route differently based on it yet. Conditional routing is planned for a later milestone.

### `research`

Asks the model to produce concise research notes for the question.

At this stage, the research node uses only the LLM. It does not yet use PostgreSQL documents, web search, or a vector database.

### `generate_answer`

Uses the question and research notes to generate a final answer. Its prompt asks for:

- concise wording
- a short title
- paragraphs and bullets where useful
- tables only when useful
- no workflow discussion
- no unnecessary research-paper formatting

The UI renders the Markdown returned by this node.

### `validate_answer`

Performs a simple non-LLM validation. It marks the answer as `valid` when the answer is not empty.

This is intentionally simple. A future version can add structured validation, factual checks, retries, or human approval.

## 10. LLM request logging flow

The logging code lives in [logging.py](backend/app/graph/logging.py).

For each model call, `RequestLogger`:

1. Inserts a `started` row.
2. Calls the model.
3. Stores the response and marks the row `completed`.
4. Stores duration in milliseconds.
5. If the model fails, stores the error and marks the row `failed`.

The graph builder creates a request-specific graph with a logger. The ordinary cached graph remains available for visualization and development use, while research executions receive a logger connected to the current database session.

## 11. Frontend behavior

The frontend is intentionally small and lives mainly in [main.jsx](frontend/src/main.jsx).

On startup it calls:

```http
GET http://127.0.0.1:8000/projects
```

The project list is rendered as buttons. Selecting a project shows:

- project name
- project description
- research question textarea
- research button
- formatted answer

When the user clicks Research:

1. The frontend creates a session.
2. It starts research for that session.
3. It receives the generated answer.
4. It renders the answer with `ReactMarkdown` and `remark-gfm`.

This Markdown renderer is important. Without it, headings, bold text, tables, and bullet lists appear as raw characters such as `###`, `**`, and `|`.

## 12. Running the project

### Backend dependencies

From the project root:

```powershell
python -m pip install -r requirements.txt
```

### Database setup

The configured connection uses the `postgres` database and `prja` schema.

Run the base schema and seed data:

```powershell
psql -U postgres -d postgres -f schema.sql
psql -U postgres -d postgres -f seed.sql
```

Run the logging migration once:

```powershell
psql -U postgres -d postgres -f logging.sql
```

### Start the backend

```powershell
cd backend
$env:PYTHONPATH="."
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI documentation is available at:

```text
http://127.0.0.1:8000/docs
```

### Start the frontend

In another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## 13. Testing

Run the tests from the project root:

```powershell
$env:PYTHONPATH="backend"
pytest -q backend/tests
```

Current tests cover:

- health endpoint
- project creation
- project listing
- classification node behavior
- answer generation node behavior
- answer validation behavior

The API tests override the production database dependency with an in-memory SQLite database. This keeps tests independent of PostgreSQL.

The node tests use a fake LLM, so they do not consume Groq tokens.

## 14. Graph visualization

The development utility [export_graph.py](backend/export_graph.py) exports the graph as a PNG.

Run:

```powershell
cd backend
$env:PYTHONPATH="."
python export_graph.py
```

The output is written to:

```text
backend/graph.png
```

## 15. Error handling

The application currently handles errors in a simple way:

- invalid request bodies are rejected by Pydantic
- missing projects and sessions return HTTP 404
- failed research calls mark the session as `failed`
- failed model calls are logged in `llm_requests`
- database errors return HTTP 503 with a useful setup message
- frontend request failures are displayed in an error banner

This is deliberately smaller than a production exception framework so that the data flow remains easy to follow.

## 16. Why LangGraph is used

A normal LangChain chain could call the model three times in sequence. LangGraph is useful here because it gives the workflow explicit state and named steps.

The advantages become more important as the project grows:

- conditional routing can send simple questions directly to an answer node
- document lookup can become a separate node
- search can become a tool node
- validation can route back into a retry loop
- human approval can pause the graph
- streaming can expose node progress
- state can be inspected during execution
- logging can be attached to individual nodes

The graph is intentionally explicit instead of hidden inside a large agent abstraction.

## 17. What is not built yet

These are planned extensions, not current features:

1. Conditional routing for simple versus research questions.
2. PostgreSQL document lookup inside the graph.
3. RAG with embeddings and retrieval.
4. Web search tools.
5. Structured answer validation and retry loops.
6. Human approval checkpoints.
7. Streaming graph events to React.
8. Authentication and user ownership enforcement.
9. Background research jobs.
10. Evaluation datasets and LangSmith tracing.

The current structure leaves clear places for those additions without requiring a rewrite.

## 18. Suggested learning exercises

### Exercise 1: Add a direct-answer route

Use the `category` value from `classify_question` to route simple questions to a new `direct_answer` node and research questions through the existing `research` node.

### Exercise 2: Add document context

Load documents for `project_id` in a new graph node and include their content in the research prompt.

### Exercise 3: Add a retry loop

Change `validate_answer` so an invalid answer routes back to `generate_answer`, with a maximum retry count stored in state.

### Exercise 4: Inspect request performance

Use `llm_requests.duration_ms` to compare the time spent in classification, research, and answer generation.

### Exercise 5: Add a session history panel

Call `GET /sessions/{session_id}` after research and render the messages returned by the backend.

