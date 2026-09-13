from datetime import UTC, datetime

from learning_orchestrator.scheduling import next_review_at


def test_low_retrieval_score_is_scheduled_earlier() -> None:
    now = datetime(2026, 9, 13, tzinfo=UTC)
    assert (next_review_at(0.2, now=now) - now).days == 1
    assert (next_review_at(0.95, now=now) - now).days == 14
