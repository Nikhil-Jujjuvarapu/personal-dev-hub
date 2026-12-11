from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
Base.metadata.create_all(engine)

def override_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_db

def test_health():
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_project_creation_and_listing():
    client = TestClient(app)
    created = client.post("/projects", json={"name": "Test project", "description": "A test"})
    assert created.status_code == 201
    assert created.json()["name"] == "Test project"
    listed = client.get("/projects")
    assert listed.status_code == 200
    assert listed.json()[0]["name"] == "Test project"
