from functools import lru_cache
from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from ..config import get_settings
from .nodes import classify_question, generate_answer, research, validate_answer
from .logging import RequestLogger
from .state import ResearchState

def build_llm():
    settings = get_settings()
    if settings.llm_provider.lower() == "groq":
        return ChatGroq(model=settings.llm_model, api_key=settings.groq_api_key, max_tokens=settings.llm_max_tokens)
    if settings.llm_provider.lower() == "openai":
        return ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key, max_tokens=settings.llm_max_tokens)
    return ChatOllama(model=settings.llm_model, num_predict=settings.llm_max_tokens)

def build_graph(llm, logger: RequestLogger | None = None):
    graph = StateGraph(ResearchState)
    graph.add_node("classify_question", lambda state: classify_question(state, llm, logger))
    graph.add_node("research", lambda state: research(state, llm, logger))
    graph.add_node("generate_answer", lambda state: generate_answer(state, llm, logger))
    graph.add_node("validate_answer", validate_answer)
    graph.add_edge(START, "classify_question")
    graph.add_edge("classify_question", "research")
    graph.add_edge("research", "generate_answer")
    graph.add_edge("generate_answer", "validate_answer")
    graph.add_edge("validate_answer", END)
    return graph.compile()

@lru_cache
def get_graph():
    return build_graph(build_llm())

def get_request_graph(logger: RequestLogger):
    return build_graph(build_llm(), logger)
