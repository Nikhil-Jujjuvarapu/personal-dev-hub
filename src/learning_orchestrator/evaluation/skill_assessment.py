from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime

from learning_orchestrator.domain.enums import EvidenceType, MasteryState
from learning_orchestrator.domain.models import Assessment, EvidenceRecord, Skill


APPLICATION_EVIDENCE = {
    EvidenceType.CODE,
    EvidenceType.PROJECT,
    EvidenceType.DESIGN,
    EvidenceType.DEBUGGING,
    EvidenceType.REAL_WORLD_APPLICATION,
}
TRANSFER_EVIDENCE = {EvidenceType.TRANSFER_PROBLEM, EvidenceType.TEACHING, EvidenceType.INTERVIEW}


def _average(values: list[float]) -> float:
    return round(sum(values) / len(values), 3) if values else 0.0


def assess_skill(skill: Skill, evidence: list[EvidenceRecord]) -> Assessment:
    """Produce a multi-dimensional assessment, not an activity score."""
    by_type: dict[EvidenceType, list[EvidenceRecord]] = defaultdict(list)
    for item in evidence:
        by_type[item.evidence_type].append(item)

    knowledge = _average(
        [
            item.strength
            for kind in (EvidenceType.READ, EvidenceType.NOTES, EvidenceType.EXPLAINED)
            for item in by_type[kind]
        ]
    )
    application = _average([item.strength for item in evidence if item.evidence_type in APPLICATION_EVIDENCE])
    retrieval = [item.score if item.score is not None else item.strength for item in by_type[EvidenceType.QUIZ_RESULT]]
    retention = _average(retrieval)
    transfer = _average([item.strength for item in evidence if item.evidence_type in TRANSFER_EVIDENCE])
    independence = _average(
        [
            item.strength
            for item in evidence
            if item.evidence_type
            in {EvidenceType.CODE, EvidenceType.DEBUGGING, EvidenceType.PROJECT, EvidenceType.TRANSFER_PROBLEM}
        ]
    )
    strongest = max((item.strength for item in evidence), default=0.0)
    newest = max((item.occurred_at for item in evidence), default=None)
    stale = bool(newest and (datetime.now(UTC) - newest).days > 45)

    if stale:
        state = MasteryState.STALE
    elif strongest == 0:
        state = MasteryState.UNKNOWN
    elif application >= 0.8 and transfer >= 0.7 and retention >= 0.7:
        state = MasteryState.MASTERED
    elif application >= 0.7 and retention >= 0.6:
        state = MasteryState.STRONG
    elif application >= 0.55 or retention >= 0.65:
        state = MasteryState.DEMONSTRATED
    elif len(evidence) >= 2:
        state = MasteryState.PRACTICING
    elif strongest >= 0.25:
        state = MasteryState.EXPOSED
    else:
        state = MasteryState.LEARNING

    rationale = (
        f"Based on {len(evidence)} evidence item(s): knowledge={knowledge:.2f}, "
        f"application={application:.2f}, retention={retention:.2f}, "
        f"transfer={transfer:.2f}, independence={independence:.2f}."
    )
    return Assessment(
        skill_id=skill.id,
        knowledge=knowledge,
        application=application,
        retention=retention,
        transfer=transfer,
        independence=independence,
        mastery_state=state,
        rationale=rationale,
    )
