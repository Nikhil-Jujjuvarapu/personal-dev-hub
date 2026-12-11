from types import SimpleNamespace

from app.graph.nodes import classify_question, generate_answer, validate_answer

class FakeLLM:
    def __init__(self, *answers):
        self.answers = iter(answers)

    def invoke(self, _prompt):
        return SimpleNamespace(content=next(self.answers))

def test_nodes_transform_state():
    state = {"question": "What is LangGraph?", "research_notes": "It models workflows."}
    assert classify_question(state, FakeLLM("research"))["category"] == "research"
    assert generate_answer(state, FakeLLM("LangGraph models stateful workflows."))["answer"].startswith("LangGraph")
    assert validate_answer({"answer": "A useful answer"}) == {"validation_result": "valid"}
