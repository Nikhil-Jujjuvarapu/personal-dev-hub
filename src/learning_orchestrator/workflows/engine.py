from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Any
from uuid import uuid4

import yaml

from learning_orchestrator.agents.base import AgentContext
from learning_orchestrator.agents.registry import AgentRegistry
from learning_orchestrator.repositories.base import ProgressRepository
from learning_orchestrator.tools.registry import ToolRegistry


@dataclass(frozen=True)
class WorkflowStep:
    capability: str


@dataclass(frozen=True)
class WorkflowDefinition:
    id: str
    description: str
    steps: list[WorkflowStep]


class WorkflowEngine:
    def __init__(
        self, registry: AgentRegistry, repository: ProgressRepository, tools: ToolRegistry | None = None
    ) -> None:
        self.registry = registry
        self.repository = repository
        self.tools = tools
        self.workflows: dict[str, WorkflowDefinition] = {}

    def load_yaml(self, path: str | Path) -> None:
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        for item in raw.get("workflows", []):
            self.workflows[item["id"]] = WorkflowDefinition(
                id=item["id"],
                description=item.get("description", ""),
                steps=[WorkflowStep(capability=step["capability"]) for step in item.get("steps", [])],
            )

    def run(self, workflow_id: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        if workflow_id not in self.workflows:
            raise KeyError(f"Unknown workflow '{workflow_id}'")
        payload = payload or {}
        execution_id = str(uuid4())
        output: dict[str, Any] = {"workflow_id": workflow_id, "execution_id": execution_id, "steps": []}
        for step in self.workflows[workflow_id].steps:
            agent = self.registry.discover(step.capability, set(payload))
            started = perf_counter()
            result = agent.instance.execute(
                AgentContext(
                    repository=self.repository,
                    workflow_id=workflow_id,
                    execution_id=execution_id,
                    payload=payload,
                    tools=self.tools,
                    configuration=agent.spec.configuration,
                )
            )
            elapsed_ms = round((perf_counter() - started) * 1000, 2)
            record = {
                "agent_id": agent.spec.id,
                "agent_version": agent.spec.version,
                "capability": step.capability,
                "input_keys": sorted(payload),
                "output_keys": sorted(result.output),
                "execution_ms": elapsed_ms,
                "decisions": result.decisions,
                "confidence": result.confidence,
                "tools": sorted(agent.spec.tools),
            }
            self.repository.append_audit_event("AGENT_EXECUTED", record)
            for event_type, event_payload in result.events:
                self.repository.append_audit_event(str(event_type), event_payload)
            output["steps"].append({**record, "output": result.output})
        return output
