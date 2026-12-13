from langchain_groq import ChatGroq

from app.core.config import settings


llm = ChatGroq(
    model=settings.model_name,
    api_key=settings.groq_api_key,
    max_tokens=settings.max_output_tokens,
    temperature=0,
)

