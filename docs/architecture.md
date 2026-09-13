# Architecture proposal

## Existing repository assessment

The repository was reset before this build. It contained learning-hub documentation only, with no application, database, build tooling, or code worth reusing. The prior generic learning roadmap remains useful as personal context; the implementation is a greenfield Python application.

## Design decision

The MVP uses a deterministic local core. SQLite stores state, YAML configures agents and workflows, and Python selects agents by capability. LLM integration is deliberately absent from the core: it is useful later for quiz generation, explanation critique, and resource analysis, but not for counters, dates, persistence, or routing.

## Layers

1. **Interface** — CLI now; API and web UI can be added without touching domain logic.
2. **Orchestration** — `Orchestrator` delegates to the workflow engine; it never references concrete agent classes.
3. **Agent registry** — YAML `AgentSpec` definitions are validated, dynamically imported, enabled/disabled, versioned, and selected by capability plus priority.
4. **Agents** — independent roadmap, learning, retrieval, assessment, and weekly-review implementations.
5. **Services** — application-level commands add skills, concepts, goals, and evidence.
6. **Domain and evaluation** — typed models plus transparent multi-dimensional assessment and revision scheduling.
7. **Repositories and events** — a repository protocol isolates SQLite; audit events preserve execution and decision records.

## Core request flow

```mermaid
flowchart LR
  CLI[CLI / future API] --> SVC[Progress service]
  CLI --> ORCH[Orchestrator]
  ORCH --> WF[Workflow engine]
  WF --> REG[Agent registry]
  REG --> AGENT[Capability-selected agent]
  AGENT --> REPO[Repository protocol]
  SVC --> REPO
  REPO --> DB[(SQLite)]
  AGENT --> AUDIT[Audit event log]
```

## Extensibility contract

To add an agent, implement `execute(AgentContext) -> AgentResult`, then add an `AgentSpec` to `config/agents.yaml`. To route it, add its capability to a workflow in `config/workflows.yaml`. The orchestrator is unchanged.

To add an LLM, GitHub, web-search, or scheduler tool, introduce a capability-facing adapter and register its `ToolSpec` in `config/tools.yaml`; grant the required capability through the agent specification. Existing agents do not need to import vendor clients. A proposed AI-created agent must remain unregistered until validation, tests, sandboxing, and explicit human approval succeed.

## Deliberate MVP boundaries

- No autonomous loops or agent-to-agent chat.
- No opaque global progress number.
- No external API or LLM dependency.
- No automatic roadmap mutation.
- No direct execution of LLM-generated code.

These constraints make the foundation testable and safe while leaving clean seams for later phases.
