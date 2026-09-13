from learning_orchestrator.bootstrap import build_orchestrator
from learning_orchestrator.domain.enums import EvidenceType, MasteryState


def test_evidence_to_assessment_to_review_to_recommendation(tmp_path) -> None:
    database_url = f"sqlite:///{(tmp_path / 'progress.db').as_posix()}"
    orchestrator, service = build_orchestrator(database_url)

    skill = service.add_skill("RAG", "Retrieval-augmented generation")
    concept = service.add_concept("RAG", "Chunking strategy")
    service.add_goal("Build a RAG prototype", "Demonstrate chunking and retrieval trade-offs")

    service.record_evidence("RAG", EvidenceType.READ, "Read official retrieval documentation")
    service.record_evidence(
        "RAG",
        EvidenceType.CODE,
        "Implemented a chunking comparison",
        concept_ref=str(concept.id),
    )
    service.record_evidence(
        "RAG",
        EvidenceType.QUIZ_RESULT,
        "Explained chunk overlap and trade-offs from memory",
        concept_ref=str(concept.id),
        score=0.8,
    )

    quiz = orchestrator.run("retrieval-practice", {"skill": "RAG"})
    assert quiz["steps"][0]["output"]["answers_revealed"] is False
    assert "Chunking strategy" in quiz["steps"][0]["output"]["quiz"][0]["prompt"]

    recommendation = orchestrator.run("recommend-next-action", {"skill": str(skill.id)})
    assert recommendation["steps"][-1]["output"]["recommendation"]["skill_id"] == str(skill.id)

    updated = service.repository.get_skill(str(skill.id))
    assert updated is not None
    assert updated.mastery_state in {MasteryState.PRACTICING, MasteryState.DEMONSTRATED, MasteryState.STRONG}

    review = orchestrator.run("weekly-review")
    report = review["steps"][-1]["output"]["weekly_review"]
    assert report["evidence_recorded"] == 3
    assert report["demonstration_evidence"] == 1
