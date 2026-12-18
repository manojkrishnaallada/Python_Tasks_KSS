# ============================================================
# 🎓 FastAPI Student Management System (CRUD) - MySQL Version
# pip install fastapi uvicorn sqlalchemy pymysql cryptography
# ============================================================

from typing import List

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ------------------------------------------------------------
# 🚀 App
# ------------------------------------------------------------
app = FastAPI()

# ------------------------------------------------------------
# 🗄️ MySQL Configuration
# ------------------------------------------------------------
# ⚠️ Change YOUR_PASSWORD to your own MySQL root password.
# The database "student_db" must exist first:  CREATE DATABASE student_db;
DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/sms_db"

'''
mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/student_db
│      │         │    │             │         │    │
│      │         │    │             │         │    └── Database name
│      │         │    │             │         └────── Port
│      │         │    │             └──────────────── Hostname
│      │         │    └────────────────────────────── Password
│      │         └─────────────────────────────────── Username
│      └───────────────────────────────────────────── Driver
└──────────────────────────────────────────────────── Database type
'''

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

# ------------------------------------------------------------
# 🧱 Table Model
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255))
    age = Column(Integer)
    course = Column(String(255))
    marks = Column(Float)

# Create table
Base.metadata.create_all(bind=engine)

# ------------------------------------------------------------
# 🧾 Schema (Pydantic)
# ------------------------------------------------------------
# Data sent by the client (id is NOT sent, MySQL generates it)
class StudentIn(BaseModel):
    name: str
    age: int
    course: str
    marks: float

# Data returned to the client (same fields + id)
class Student(StudentIn):
    model_config = ConfigDict(from_attributes=True)

    id: int

# ------------------------------------------------------------
# 🔌 DB Dependency
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------------------------------------------------
# 🏠 Home
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "FastAPI + MySQL Student Management 🚀"}

# ------------------------------------------------------------
# ✅ CREATE   (POST /students)
# ------------------------------------------------------------
@app.post("/students")
def add_student(student: StudentIn, db: Session = Depends(get_db)):
    new_student = StudentDB(
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {"message": "Student added successfully"}

# ------------------------------------------------------------
# ✅ READ ALL   (GET /students)
# ------------------------------------------------------------
@app.get("/students", response_model=List[Student])
def get_all(db: Session = Depends(get_db)):
    students = db.query(StudentDB).all()
    return students

# ------------------------------------------------------------
# ✅ READ ONE   (GET /students/{id})
# ------------------------------------------------------------
@app.get("/students/{id}", response_model=Student)
def get_one(id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student

# ------------------------------------------------------------
# ✅ UPDATE   (PUT /students/{id})
# ------------------------------------------------------------
@app.put("/students/{id}")
def update(id: int, updated: StudentIn, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == id).first()

    # Check whether the student exists before updating
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = updated.name
    student.age = updated.age
    student.course = updated.course
    student.marks = updated.marks

    db.commit()
    db.refresh(student)

    return {"message": "Student updated successfully"}

# ------------------------------------------------------------
# ✅ DELETE   (DELETE /students/{id})
# ------------------------------------------------------------
@app.delete("/students/{id}")
def delete(id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully"}
