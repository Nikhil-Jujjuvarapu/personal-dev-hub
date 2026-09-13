from __future__ import annotations

from pathlib import Path

import yaml

from learning_orchestrator.agents.registry import AgentRegistry
from learning_orchestrator.orchestrator import Orchestrator
from learning_orchestrator.repositories.sqlite import SQLiteProgressRepository
from learning_orchestrator.services.progress import ProgressService
from learning_orchestrator.tools.registry import ToolRegistry
from learning_orchestrator.workflows.engine import WorkflowEngine


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def build_orchestrator(database_url: str | None = None) -> tuple[Orchestrator, ProgressService]:
    root = project_root()
    repository = SQLiteProgressRepository(database_url or f"sqlite:///{root / 'data' / 'progress.db'}")
    registry = AgentRegistry()
    registry.load_yaml(root / "config" / "agents.yaml")
    tools = ToolRegistry()
    tools.load_yaml(root / "config" / "tools.yaml")
    workflows = WorkflowEngine(registry, repository, tools)
    workflows.load_yaml(root / "config" / "workflows.yaml")
    scoring = yaml.safe_load((root / "config" / "scoring.yaml").read_text(encoding="utf-8"))
    service = ProgressService(repository, scoring["evidence_strengths"])
    return Orchestrator(registry, repository, workflows), service
