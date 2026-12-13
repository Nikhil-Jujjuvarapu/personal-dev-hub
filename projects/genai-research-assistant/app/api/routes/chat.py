from fastapi import APIRouter, HTTPException
from langchain_core.messages import HumanMessage

from app.core.config import settings
from app.agents.research.graph import graph
from app.schemas.chat import ChatRequest, ChatResponse


router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = graph.invoke({"messages": [HumanMessage(content=request.message)]})
        response_text = result["messages"][-1].content
        if not isinstance(response_text, str):
            response_text = str(response_text)
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="The language model is temporarily unavailable.",
        ) from None

    return ChatResponse(response=response_text, model=settings.model_name)
