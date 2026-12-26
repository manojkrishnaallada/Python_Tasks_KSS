# Student Management System (CRUD) - FastAPI + MySQL
# First run in MySQL:  CREATE DATABASE student_db;
# Uvicorn is the server that runs FastAPI
import uvicorn
# FastAPI builds the APIs; HTTPException returns errors
from fastapi import FastAPI, HTTPException, Depends
# CORS lets the UI on another port call this API
from fastapi.middleware.cors import CORSMiddleware
# Pydantic checks the request data
from pydantic import BaseModel, ConfigDict, Field
# SQLAlchemy connects Python to MySQL
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# Create the FastAPI app
app = FastAPI()

# Allow requests from the browser page
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# MySQL configuration: mysql+pymysql://username:password@host:port/database
DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/student_db"

# Engine manages the database connection
engine = create_engine(DATABASE_URL)
# A session is used to run queries
SessionLocal = sessionmaker(bind=engine)
# Parent class for table models
Base = declarative_base()


# Each attribute below is a column in the students table
class StudentDB(Base):
    __tablename__ = "students_v3"  # new table with the extra columns

    id = Column(Integer, primary_key=True, index=True)  # auto increment
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    gender = Column(String(10), nullable=False)


# Creates the table if it does not exist
Base.metadata.create_all(bind=engine)


# Request body: required fields and their limits
class Student(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=1, le=120)
    course: str = Field(min_length=1, max_length=100)
    department: str = Field(min_length=1, max_length=100)
    gender: str = Field(min_length=1, max_length=10)


# Response data: the same fields plus id
class StudentOut(Student):
    id: int
    model_config = ConfigDict(from_attributes=True)


# Opens a session for each request and closes it afterwards
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Home route to check that the API is running
@app.get("/")
def home():
    return {"message": "FastAPI + MySQL Student Management System"}


# CREATE: add a new student (201 = created)
@app.post("/students", status_code=201)
def add_student(data: Student, db: Session = Depends(get_db)):
    new_student = StudentDB(
        name=data.name,
        age=data.age,
        course=data.course,
        department=data.department,
        gender=data.gender
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {"message": "Student added successfully"}


# READ: get all students
@app.get("/students")
def get_students(db: Session = Depends(get_db)):
    students = db.query(StudentDB).all()
    return {"count": len(students), "data": [StudentOut.model_validate(s) for s in students]}


# READ: get one student; {student_id} is a path parameter
@app.get("/students/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return StudentOut.model_validate(student)


# UPDATE: change the details of one student
@app.put("/students/{student_id}")
def update_student(student_id: int, data: Student, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = data.name
    student.age = data.age
    student.course = data.course
    student.department = data.department
    student.gender = data.gender

    db.commit()
    db.refresh(student)

    return {"message": "Student updated successfully"}


# DELETE: remove one student
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully"}


# Runs only when this file is started with python
if __name__ == "__main__":
    # Running API server on port 8000
    uvicorn.run(app, port=8000)
