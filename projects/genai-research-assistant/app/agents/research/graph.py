from langgraph.graph import StateGraph, START, END
from .state import State
from .nodes import chatbot_node

graph_builder = StateGraph(State)

# Add the node
graph_builder.add_node("chatbot", chatbot_node)

# Connect START -> chatbot -> END
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

# Compile the graph into a runnable app
graph = graph_builder.compile()
