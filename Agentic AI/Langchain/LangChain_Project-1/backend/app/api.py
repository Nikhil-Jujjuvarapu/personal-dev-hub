from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from .db import get_db
from .models import Address, Document, Message, Project, ResearchSession, Product, StoreOrder, SupportIssue, User
from .schemas import AddressRead, DocumentCreate, DocumentRead, ProjectCreate, ProjectRead, ResearchResult, SessionCreate, SessionRead, ProductRead, OrderRead, IssueRead, StoreDashboard, SearchResult
from .services import load_session, run_research

router = APIRouter()

@router.post("/projects", response_model=ProjectRead, status_code=201)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    project = Project(**payload.model_dump())
    db.add(project); db.commit(); db.refresh(project)
    return project

@router.get("/projects", response_model=list[ProjectRead])
def list_projects(db: Session = Depends(get_db)):
    return list(db.scalars(select(Project).order_by(Project.id)))

@router.get("/projects/{project_id}", response_model=ProjectRead)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found")
    return project

@router.post("/projects/{project_id}/sessions", response_model=SessionRead, status_code=201)
def create_session(project_id: int, payload: SessionCreate, db: Session = Depends(get_db)):
    if not db.get(Project, project_id): raise HTTPException(404, "Project not found")
    session = ResearchSession(project_id=project_id, question=payload.question)
    db.add(session); db.flush(); db.add(Message(session_id=session.id, role="user", content=payload.question)); db.commit()
    return load_session(db, session.id)

@router.get("/sessions/{session_id}", response_model=SessionRead)
def get_session(session_id: int, db: Session = Depends(get_db)):
    session = load_session(db, session_id)
    if not session: raise HTTPException(404, "Session not found")
    return session

@router.post("/sessions/{session_id}/research", response_model=ResearchResult)
def research_session(session_id: int, db: Session = Depends(get_db)):
    session = db.get(ResearchSession, session_id)
    if not session: raise HTTPException(404, "Session not found")
    try: answer = run_research(db, session)
    except Exception as exc: raise HTTPException(502, f"Research workflow failed: {exc}") from exc
    return ResearchResult(session_id=session.id, status=session.status, answer=answer)

@router.get("/projects/{project_id}/documents", response_model=list[DocumentRead])
def list_documents(project_id: int, db: Session = Depends(get_db)):
    if not db.get(Project, project_id): raise HTTPException(404, "Project not found")
    return list(db.scalars(select(Document).where(Document.project_id == project_id).order_by(Document.id)))

@router.post("/projects/{project_id}/documents", response_model=DocumentRead, status_code=201)
def create_document(project_id: int, payload: DocumentCreate, db: Session = Depends(get_db)):
    if not db.get(Project, project_id): raise HTTPException(404, "Project not found")
    document = Document(project_id=project_id, **payload.model_dump())
    db.add(document); db.commit(); db.refresh(document)
    return document

@router.get("/store/dashboard", response_model=StoreDashboard)
def store_dashboard(db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == "nikhil@example.com"))
    return StoreDashboard(
        products=list(db.scalars(select(Product).where(Product.is_active.is_(True)).order_by(Product.id).limit(8))),
        addresses=list(db.scalars(select(Address).order_by(Address.id).limit(8))),
        orders=list(db.scalars(select(StoreOrder).order_by(StoreOrder.placed_at.desc()).limit(8))),
        issues=list(db.scalars(select(SupportIssue).order_by(SupportIssue.created_at.desc()).limit(8))),
        featured_user=user.name if user else "Demo customer",
    )

@router.get("/store/products", response_model=list[ProductRead])
def store_products(category: str | None = None, db: Session = Depends(get_db)):
    query = select(Product).where(Product.is_active.is_(True)).order_by(Product.id)
    if category: query = query.where(Product.category.ilike(f"%{category}%"))
    return list(db.scalars(query))

@router.get("/store/orders", response_model=list[OrderRead])
def store_orders(user_id: int | None = None, db: Session = Depends(get_db)):
    query = select(StoreOrder).order_by(StoreOrder.placed_at.desc())
    if user_id: query = query.where(StoreOrder.user_id == user_id)
    return list(db.scalars(query))

@router.get("/store/issues", response_model=list[IssueRead])
def store_issues(status: str | None = None, db: Session = Depends(get_db)):
    query = select(SupportIssue).order_by(SupportIssue.created_at.desc())
    if status: query = query.where(SupportIssue.status == status)
    return list(db.scalars(query))

@router.get("/store/search", response_model=SearchResult)
def store_search(q: str, db: Session = Depends(get_db)):
    """Small DB search tool: a good first tool for a LangGraph agent to call."""
    term = f"%{q.strip()}%"
    products = db.scalars(select(Product).where(Product.is_active.is_(True), or_(Product.name.ilike(term), Product.category.ilike(term), Product.description.ilike(term))).limit(10))
    orders = db.scalars(select(StoreOrder).where(StoreOrder.status.ilike(term)).limit(10))
    issues = db.scalars(select(SupportIssue).where(or_(SupportIssue.subject.ilike(term), SupportIssue.description.ilike(term), SupportIssue.status.ilike(term))).limit(10))
    return SearchResult(products=list(products), orders=list(orders), issues=list(issues))
