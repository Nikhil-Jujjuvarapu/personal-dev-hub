from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from .api import router
from .config import get_settings

app = FastAPI(title="AI Research Workspace", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_origin_list, allow_methods=["*"], allow_headers=["*"], allow_credentials=True)
app.include_router(router)

@app.exception_handler(SQLAlchemyError)
def database_error(_request: Request, _exc: SQLAlchemyError):
    return JSONResponse(status_code=503, content={"detail": "Database is not ready. Check DATABASE_URL and run schema.sql (then seed.sql) against the configured PostgreSQL database."})

@app.get("/health")
def health():
    return {"status": "ok"}
