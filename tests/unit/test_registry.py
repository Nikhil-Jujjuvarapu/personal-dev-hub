import pytest

from learning_orchestrator.agents.registry import AgentRegistry, AgentSpec


def spec(agent_id: str, capability: str, priority: int = 100, enabled: bool = True) -> AgentSpec:
    return AgentSpec(
        id=agent_id,
        name=agent_id,
        description="test agent",
        version="1.0.0",
        capabilities={capability},
        priority=priority,
        enabled=enabled,
        implementation="learning_orchestrator.agents.builtins:RoadmapAgent",
    )


def test_registry_discovers_lowest_priority_enabled_agent() -> None:
    registry = AgentRegistry()
    registry.register(spec("slow", "demo", priority=100))
    registry.register(spec("preferred", "demo", priority=10))

    assert registry.discover("demo").spec.id == "preferred"


def test_registry_can_disable_and_replace_agent() -> None:
    registry = AgentRegistry()
    registry.register(spec("first", "demo", priority=10))
    registry.disable("first")
    with pytest.raises(LookupError):
        registry.discover("demo")

    registry.replace(spec("first", "replacement", priority=10, enabled=True))
    assert registry.discover("replacement").spec.version == "1.0.0"


def test_registry_rejects_duplicate_registration() -> None:
    registry = AgentRegistry()
    registry.register(spec("first", "demo"))
    with pytest.raises(ValueError, match="already registered"):
        registry.register(spec("first", "demo"))
