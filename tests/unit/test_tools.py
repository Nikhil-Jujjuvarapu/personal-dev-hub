from learning_orchestrator.tools.builtins import LocalRepositoryTool
from learning_orchestrator.tools.registry import ToolRegistry, ToolSpec


def test_tool_can_be_added_by_capability_without_changing_agents() -> None:
    registry = ToolRegistry()
    registry.register(
        ToolSpec(
            id="example-search",
            version="1.0.0",
            capabilities={"search.web"},
            implementation="learning_orchestrator.tools.builtins:LocalRepositoryTool",
        ),
        instance=LocalRepositoryTool(),
    )
    assert registry.discover("search.web").spec.id == "example-search"
