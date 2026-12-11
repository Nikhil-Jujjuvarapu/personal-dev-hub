from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None
    user_id: int = 1

class ProjectRead(ProjectCreate):
    id: int
    created_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)

class SessionCreate(BaseModel):
    question: str = Field(min_length=1)

class MessageRead(BaseModel):
    id: int
    role: str
    content: str
    model_config = ConfigDict(from_attributes=True)

class SessionRead(BaseModel):
    id: int
    project_id: int
    question: str
    status: str
    final_answer: str | None = None
    messages: list[MessageRead] = []
    model_config = ConfigDict(from_attributes=True)

class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    source: str | None = None

class DocumentRead(DocumentCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

class ResearchResult(BaseModel):
    session_id: int
    status: str
    answer: str

class ProductRead(BaseModel):
    id: int; name: str; category: str; description: str; price: float
    stock_quantity: int; rating: float; image_url: str | None = None
    model_config = ConfigDict(from_attributes=True)

class AddressRead(BaseModel):
    id: int; user_id: int; label: str; line1: str; line2: str | None = None
    city: str; state: str; postal_code: str; country: str
    model_config = ConfigDict(from_attributes=True)

class OrderRead(BaseModel):
    id: int; user_id: int; address_id: int | None = None; status: str
    total_amount: float; placed_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)

class IssueRead(BaseModel):
    id: int; user_id: int; order_id: int | None = None; subject: str
    description: str; status: str; priority: str; created_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)

class StoreDashboard(BaseModel):
    products: list[ProductRead]
    addresses: list[AddressRead]
    orders: list[OrderRead]
    issues: list[IssueRead]
    featured_user: str

class SearchResult(BaseModel):
    products: list[ProductRead]
    orders: list[OrderRead]
    issues: list[IssueRead]
