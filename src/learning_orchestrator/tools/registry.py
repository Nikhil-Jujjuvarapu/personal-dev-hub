from __future__ import annotations

import importlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import yaml
from pydantic import BaseModel, Field


class Tool(Protocol):
    def invoke(self, capability: str, payload: dict[str, Any]) -> dict[str, Any]: ...


class ToolSpec(BaseModel):
    id: str
    version: str
    capabilities: set[str] = Field(min_length=1)
    enabled: bool = True
    permissions: set[str] = Field(default_factory=set)
    implementation: str


@dataclass
class RegisteredTool:
    spec: ToolSpec
    instance: Tool


class ToolRegistry:
    """Tool capability registry; agents receive this seam, never vendor clients directly."""

    def __init__(self) -> None:
        self._tools: dict[str, RegisteredTool] = {}

    @staticmethod
    def _instantiate(import_path: str) -> Tool:
        module_name, class_name = import_path.rsplit(":", 1)
        return getattr(importlib.import_module(module_name), class_name)()

    def register(self, spec: ToolSpec, instance: Tool | None = None, *, replace: bool = False) -> None:
        if spec.id in self._tools and not replace:
            raise ValueError(f"Tool '{spec.id}' is already registered")
        self._tools[spec.id] = RegisteredTool(spec, instance or self._instantiate(spec.implementation))

    def discover(self, capability: str) -> RegisteredTool:
        candidates = [tool for tool in self._tools.values() if tool.spec.enabled and capability in tool.spec.capabilities]
        if not candidates:
            raise LookupError(f"No enabled tool supports capability '{capability}'")
        return sorted(candidates, key=lambda item: item.spec.id)[0]

    def load_yaml(self, path: str | Path) -> None:
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        for item in raw.get("tools", []):
            self.register(ToolSpec.model_validate(item), replace=True)
