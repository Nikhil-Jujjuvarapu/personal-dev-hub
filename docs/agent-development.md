# Agent development guide

## Agent contract

An agent implements:

```python
def execute(context: AgentContext) -> AgentResult: ...
```

`AgentContext` supplies a repository, workflow/execution identifiers, validated configuration, and workflow payload. `AgentResult` returns structured output, auditable decisions, and events. Agents should not depend on the CLI, SQLite implementation, or another concrete agent.

## Register an agent

1. Implement the agent in `src/learning_orchestrator/agents/`.
2. Add a YAML `AgentSpec` with a unique ID, version, capabilities, permissions, tools, priority, and import path.
3. Add a capability step to a workflow config.
4. Add unit tests for behavior and a workflow integration test.

The registry imports the configured class and selects the lowest-priority-number enabled agent for a capability. Replacement is configuration-based: point a new specification at a newer implementation and retain the version in audit records.

## Safety requirements

Agents may propose actions, but they must not self-register code, silently change major goals, or assume tools beyond their declared permissions. Future LLM-created agents require validation, capability review, tests, sandbox execution, and human approval before registration.
