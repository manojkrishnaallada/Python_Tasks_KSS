# ============================================================
# 🎓 FastAPI Student Management System (CRUD) - SQLite Database Version
# ============================================================

from typing import List

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# ------------------------------------------------------------
# 🚀 Create FastAPI App
# ------------------------------------------------------------
app = FastAPI()

# ------------------------------------------------------------
# 🗄️ Database Configuration
# ------------------------------------------------------------
DATABASE_URL = "sqlite:///./students.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

# ------------------------------------------------------------
# 🧱 Database Model (Table)
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    age = Column(Integer)
    course = Column(String)
    marks = Column(Float)

# Create table
Base.metadata.create_all(bind=engine)

# ------------------------------------------------------------
# 🧾 Pydantic Schemas
# ------------------------------------------------------------
# Data sent by the client (id is NOT sent, the database generates it)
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
# 🔌 Dependency (DB Session)
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------------------------------------------------
# 🏠 Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "FastAPI Student Management with SQLite DB 🚀"}

# ------------------------------------------------------------
# ✅ 1. CREATE STUDENT   (POST /students)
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
# ✅ 2. READ ALL STUDENTS   (GET /students)
# ------------------------------------------------------------
@app.get("/students", response_model=List[Student])
def get_all_students(db: Session = Depends(get_db)):
    students = db.query(StudentDB).all()
    return students

# ------------------------------------------------------------
# ✅ 3. READ SINGLE STUDENT   (GET /students/{id})
# ------------------------------------------------------------
@app.get("/students/{id}", response_model=Student)
def get_student_by_id(id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student

# ------------------------------------------------------------
# ✅ 4. UPDATE STUDENT   (PUT /students/{id})
# ------------------------------------------------------------
@app.put("/students/{id}")
def update_student(id: int, updated: StudentIn, db: Session = Depends(get_db)):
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
# ✅ 5. DELETE STUDENT   (DELETE /students/{id})
# ------------------------------------------------------------
@app.delete("/students/{id}")
def delete_student(id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully"}

# ------------------------------------------------------------
# ▶️ Run Server
# ------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("student_db:app", host="127.0.0.1", port=8000, reload=True)
