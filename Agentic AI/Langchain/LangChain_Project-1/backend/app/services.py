from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from .graph.graph import get_request_graph
from .graph.logging import RequestLogger
from .models import Message, ResearchSession

def run_research(db: Session, session: ResearchSession) -> str:
    session.status = "running"
    db.commit()
    try:
        logger = RequestLogger(db, session.id)
        result = get_request_graph(logger).invoke({"session_id": session.id, "project_id": session.project_id, "question": session.question})
        answer = result.get("answer", "")
        session.status = "completed"
        session.final_answer = answer
        db.add(Message(session_id=session.id, role="assistant", content=answer))
        db.commit()
        return answer
    except Exception:
        session.status = "failed"
        db.commit()
        raise

def load_session(db: Session, session_id: int) -> ResearchSession | None:
    return db.scalar(select(ResearchSession).options(selectinload(ResearchSession.messages)).where(ResearchSession.id == session_id))
