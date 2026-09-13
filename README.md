# AI/ML Learning Progress Orchestrator

An evidence-driven learning system that answers: **based on what I can actually do, what should I learn, practice, build, or revisit next?**

It deliberately separates activity from evidence. Reading or watching creates exposure; retrieval, implementation, debugging, design work, and transfer problems create stronger evidence.

## MVP capabilities

- Skills, concepts, learning goals, and evidence stored locally in SQLite
- Capability-driven agent registry loaded from YAML configuration
- Configured workflows with structured audit records
- Multi-dimensional skill assessment: knowledge, application, retention, transfer, and independence
- Attempt-first retrieval prompts and evidence-based revision scheduling
- Honest weekly review and user-controlled roadmap recommendations

## Architecture

| Directory | Purpose |
| --- | --- |
| `src/learning_orchestrator/` | Domain, orchestration, agents, workflows, repository, services, CLI |
| `config/` | Agent, workflow, and scoring configuration |
| `tests/` | Unit and integration tests |
| `docs/` | Architecture, learning model, agent extension guide, draw.io diagram |
| `data/` | Local SQLite database; intentionally ignored by Git |

See [`docs/architecture.md`](docs/architecture.md) and open [`docs/architecture.drawio`](docs/architecture.drawio) in diagrams.net.

## Quick start

```powershell
uv sync
uv run learning-orchestrator add-skill "RAG" --description "Retrieval-augmented generation"
uv run learning-orchestrator add-concept "RAG" "Chunking strategy"
uv run learning-orchestrator record-evidence "RAG" CODE "Implemented a chunking comparison" --strength 0.75
uv run learning-orchestrator quiz "RAG"
uv run learning-orchestrator next-action "RAG"
uv run learning-orchestrator review
```

Run tests with `uv run pytest`.

## Operating principles

- Deterministic code handles state, scoring, scheduling, persistence, and routing.
- LLMs are optional future tools for generation and critique, never for unbounded autonomous code changes.
- Major roadmap recommendations are proposed, not silently applied.
- Agent discovery occurs by capability; the orchestrator does not name concrete agents.
