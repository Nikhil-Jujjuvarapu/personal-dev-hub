from typing import TypedDict

class ResearchState(TypedDict, total=False):
    session_id: int
    project_id: int
    question: str
    category: str
    research_notes: str
    answer: str
    validation_result: str
    error: str
