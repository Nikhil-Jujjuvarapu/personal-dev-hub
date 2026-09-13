from typing import Any


class LocalRepositoryTool:
    """Marker adapter for local persistence; domain access stays through repository interfaces."""

    def invoke(self, capability: str, payload: dict[str, Any]) -> dict[str, Any]:
        return {"capability": capability, "status": "delegated", "payload_keys": sorted(payload)}
