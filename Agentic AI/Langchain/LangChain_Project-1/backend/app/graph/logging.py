from datetime import datetime, timezone
from time import perf_counter
from typing import Callable, Any

from sqlalchemy.orm import Session

from ..config import get_settings
from ..models import LLMRequest

class RequestLogger:
    """Persists one row for each LLM invocation, including failures."""

    def __init__(self, db: Session, session_id: int):
        settings = get_settings()
        self.db = db
        self.session_id = session_id
        self.provider = settings.llm_provider
        self.model = settings.llm_model

    def invoke(self, node: str, prompt: str, call: Callable[[], Any]) -> Any:
        record = LLMRequest(
            session_id=self.session_id,
            node=node,
            provider=self.provider,
            model=self.model,
            prompt=prompt,
            status="started",
        )
        self.db.add(record)
        self.db.commit()
        started = perf_counter()
        try:
            result = call()
            content = str(result.content)
            record.response = content
            record.status = "completed"
            return result
        except Exception as exc:
            record.status = "failed"
            record.error = str(exc)
            raise
        finally:
            record.completed_at = datetime.now(timezone.utc)
            record.duration_ms = round((perf_counter() - started) * 1000)
            self.db.commit()
