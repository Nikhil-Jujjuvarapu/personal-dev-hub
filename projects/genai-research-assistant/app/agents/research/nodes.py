from langchain_core.messages import BaseMessage

from app.llm.provider import llm

from .state import State


def chatbot_node(state: State) -> dict[str, list[BaseMessage]]:
    response = llm.invoke(state["messages"])
    return {"messages": [response]}
