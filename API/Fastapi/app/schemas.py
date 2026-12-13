from pydantic import BaseModel, Field, EmailStr

class EmployeeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    department: str
    salary: float = Field(gt=0)


class EmployeeResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    department: str
    salary: float
    is_active: bool

    model_config = {"from_attributes": True}
