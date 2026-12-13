from fastapi import FastAPI, Depends, status
from .database import engine, Base
from sqlalchemy.orm import Session
from .schemas import EmployeeResponse, EmployeeCreate
from .database import get_db
from sqlalchemy import select
from .models import Employee

app = FastAPI()

# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "Employee Management API"}


@app.get("/employees", response_model=list[EmployeeResponse], status_code=status.HTTP_200_OK)
def get_employees(db: Session = Depends(get_db)):
    return db.scalars(select(Employee)).all()
     

@app.post("/employees", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    new_employee = Employee(
        name=employee.name,
        email=employee.email,
        department=employee.department,
        salary=employee.salary
    )
    try:
        # Add object to session
        db.add(new_employee)

        # Save transaction
        db.commit()

        # Retrieve database-generated values
        db.refresh(new_employee)

    except Exception:
        db.rollback()
        raise

    return new_employee
