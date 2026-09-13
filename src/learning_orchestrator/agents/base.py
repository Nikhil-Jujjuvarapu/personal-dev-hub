from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from learning_orchestrator.repositories.base import ProgressRepository
from learning_orchestrator.tools.registry import ToolRegistry


@dataclass(frozen=True)
class AgentContext:
    repository: ProgressRepository
    workflow_id: str
    execution_id: str
    payload: dict[str, Any]
    tools: ToolRegistry | None = None
    configuration: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentResult:
    output: dict[str, Any]
    events: list[tuple[str, dict[str, Any]]] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)
    confidence: float | None = None


class Agent(Protocol):
    def execute(self, context: AgentContext) -> AgentResult: ...
