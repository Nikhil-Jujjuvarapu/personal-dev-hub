# Amazonia + LangGraph Learning Workspace

Milestone 1: a small FastAPI + PostgreSQL backend, React client, explicit LangGraph workflow, and an Amazon-like store domain for learning database tools and agents.

## Run

1. Create the database and run `schema.sql`, then `seed.sql`, `commerce_schema.sql`, and `commerce_seed.sql` as described in `README_SQL.md`.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Set `DATABASE_URL` if your PostgreSQL connection differs from the default.
4. Start the API from `backend`: `uvicorn app.main:app --reload`.

The default LLM is Groq with `openai/gpt-oss-120b`, limited to 1,000 output tokens per model request. Set `GROQ_API_KEY` in `.env`. You can change `LLM_PROVIDER`, `LLM_MODEL`, or `LLM_MAX_TOKENS` for Ollama or OpenAI. The frontend defaults to `http://127.0.0.1:8000`; set `VITE_API_URL` if the API runs elsewhere.

From `frontend`, run `npm install` and `npm run dev`.

Run `python export_graph.py` from `backend` to write `backend/graph.png`.

Run `logging.sql` once against the configured PostgreSQL database to create `prja.llm_requests`. Each research run then records the three LLM calls with their node, prompt, response, status, error, and duration.

React creates a session and starts research. FastAPI stores the user message, invokes `classify_question → research → generate_answer → validate_answer`, and stores the assistant answer. Documents are stored/listed but not yet used for RAG. Authentication, search, retries, approval, streaming, and jobs are later milestones.
