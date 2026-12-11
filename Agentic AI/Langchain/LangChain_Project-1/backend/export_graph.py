from pathlib import Path
from app.graph.graph import get_graph

output = Path(__file__).parent / "graph.png"
output.write_bytes(get_graph().get_graph().draw_mermaid_png())
print(f"Saved {output}")
