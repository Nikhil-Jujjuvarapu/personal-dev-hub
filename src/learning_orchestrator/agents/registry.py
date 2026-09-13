from __future__ import annotations

import importlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, ValidationError

from learning_orchestrator.agents.base import Agent


class AgentSpec(BaseModel):
    id: str
    name: str
    description: str
    version: str
    capabilities: set[str] = Field(min_length=1)
    required_inputs: set[str] = Field(default_factory=set)
    outputs: set[str] = Field(default_factory=set)
    tools: set[str] = Field(default_factory=set)
    permissions: set[str] = Field(default_factory=lambda: {"database.read", "database.write"})
    priority: int = 100
    enabled: bool = True
    configuration: dict[str, Any] = Field(default_factory=dict)
    dependencies: set[str] = Field(default_factory=set)
    cost_estimate: str = "local"
    execution_mode: str = "synchronous"
    implementation: str


@dataclass
class RegisteredAgent:
    spec: AgentSpec
    instance: Agent


class AgentRegistry:
    """Capability index with configuration-driven discovery and replacement."""

    def __init__(self) -> None:
        self._agents: dict[str, RegisteredAgent] = {}

    @staticmethod
    def _instantiate(import_path: str) -> Agent:
        module_name, class_name = import_path.rsplit(":", 1)
        module = importlib.import_module(module_name)
        return getattr(module, class_name)()

    def register(self, spec: AgentSpec, instance: Agent | None = None, *, replace: bool = False) -> None:
        if spec.id in self._agents and not replace:
            raise ValueError(f"Agent '{spec.id}' is already registered")
        self._agents[spec.id] = RegisteredAgent(
            spec=spec, instance=instance or self._instantiate(spec.implementation)
        )

    def replace(self, spec: AgentSpec, instance: Agent | None = None) -> None:
        self.register(spec, instance, replace=True)

    def disable(self, agent_id: str) -> None:
        agent = self._agents[agent_id]
        self._agents[agent_id] = RegisteredAgent(
            spec=agent.spec.model_copy(update={"enabled": False}), instance=agent.instance
        )

    def enable(self, agent_id: str) -> None:
        agent = self._agents[agent_id]
        self._agents[agent_id] = RegisteredAgent(
            spec=agent.spec.model_copy(update={"enabled": True}), instance=agent.instance
        )

    def discover(self, capability: str, available_inputs: set[str] | None = None) -> RegisteredAgent:
        available_inputs = available_inputs or set()
        candidates = [
            agent
            for agent in self._agents.values()
            if agent.spec.enabled
            and capability in agent.spec.capabilities
            and agent.spec.required_inputs.issubset(available_inputs)
        ]
        if not candidates:
            raise LookupError(f"No enabled agent supports capability '{capability}'")
        return sorted(candidates, key=lambda item: item.spec.priority)[0]

    def list(self) -> list[AgentSpec]:
        return [item.spec for item in sorted(self._agents.values(), key=lambda item: item.spec.id)]

    def load_yaml(self, path: str | Path) -> None:
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        for item in raw.get("agents", []):
            try:
                self.register(AgentSpec.model_validate(item), replace=True)
            except ValidationError as exc:
                raise ValueError(f"Invalid agent definition in {path}: {exc}") from exc
