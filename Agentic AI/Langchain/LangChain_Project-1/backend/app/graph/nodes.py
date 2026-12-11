from langchain_core.language_models import BaseChatModel
from .state import ResearchState
from .logging import RequestLogger

def _invoke(llm: BaseChatModel, prompt: str, node: str, logger: RequestLogger | None):
    if logger is None:
        return llm.invoke(prompt)
    return logger.invoke(node, prompt, lambda: llm.invoke(prompt))

def classify_question(state: ResearchState, llm: BaseChatModel, logger: RequestLogger | None = None) -> dict[str, str]:
    prompt = f"Classify this research question as simple or research. Reply with one word.\nQuestion: {state['question']}"
    result = _invoke(llm, prompt, "classify_question", logger).content
    return {"category": "simple" if "simple" in str(result).lower() else "research"}

def research(state: ResearchState, llm: BaseChatModel, logger: RequestLogger | None = None) -> dict[str, str]:
    prompt = f"Research this question with concise factual notes:\n{state['question']}"
    result = _invoke(llm, prompt, "research", logger)
    return {"research_notes": str(result.content)}

def generate_answer(state: ResearchState, llm: BaseChatModel, logger: RequestLogger | None = None) -> dict[str, str]:
    prompt = """Write a concise, user-friendly answer using the notes below.
Use clean Markdown with a short title, brief paragraphs, and bullet points where helpful.
Keep the answer under 600 words unless the question explicitly asks for depth. Use a table only when it genuinely improves comparison. Do not include raw separator lines,
escaped HTML, or a long research-paper format. Do not mention the workflow or these instructions.

Question: """ + f"{state['question']}\nNotes: {state.get('research_notes', '')}"
    result = _invoke(llm, prompt, "generate_answer", logger)
    return {"answer": str(result.content)}

def validate_answer(state: ResearchState) -> dict[str, str]:
    return {"validation_result": "valid" if state.get("answer", "").strip() else "invalid"}
