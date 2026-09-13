from typing import Any

from learning_orchestrator.agents.registry import AgentRegistry
from learning_orchestrator.repositories.base import ProgressRepository
from learning_orchestrator.workflows.engine import WorkflowEngine


class Orchestrator:
    """Stable coordinator: workflow configuration selects capability, registry selects agent."""

    def __init__(self, registry: AgentRegistry, repository: ProgressRepository, workflows: WorkflowEngine) -> None:
        self.registry = registry
        self.repository = repository
        self.workflows = workflows

    def run(self, workflow_id: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.workflows.run(workflow_id, payload)
