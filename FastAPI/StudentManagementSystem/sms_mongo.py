# ============================================================
# 🎓 FastAPI Student Management System - MongoDB Atlas + MongoEngine
# pip install fastapi uvicorn mongoengine pymongo certifi dnspython
# ============================================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mongoengine import connect, Document, IntField, StringField, FloatField

# ------------------------------------------------------------
# 🚀 FastAPI App
# ------------------------------------------------------------
app = FastAPI()

# ------------------------------------------------------------
# 🌐 MongoDB Atlas Connection
# ------------------------------------------------------------
# ⚠️ Paste YOUR OWN connection string from MongoDB Atlas here.
# Replace <username>, <password> and <cluster> with your values.
MONGO_URL = "mongodb+srv://manojkrishnaallada_db_user:manojkrishnaallada_db_user@cluster0.nrxqn6l.mongodb.net/sms_db?retryWrites=true&w=majority"
'''
mongodb+srv://username:password@clustername.xxxxx.mongodb.net/student_db?retryWrites=true&w=majority
│              │        │        │                              │
│              │        │        │                              └── Database name
│              │        │        └──────────────────────────────── Cluster URL
│              │        └───────────────────────────────────────── Password
│              └────────────────────────────────────────────────── Username
└───────────────────────────────────────────────────────────────── MongoDB protocol
'''
import certifi
connect(host=MONGO_URL, tlsCAFile=certifi.where())

# ------------------------------------------------------------
# 🧱 MongoDB Model (Like SQLAlchemy Model)
# ------------------------------------------------------------
class StudentDB(Document):
    id = IntField(primary_key=True)
    name = StringField(required=True)
    age = IntField(required=True)
    course = StringField(required=True)
    marks = FloatField(required=True)

    meta = {
        "collection": "students"
    }

# ------------------------------------------------------------
# 🧾 Pydantic Schema
# ------------------------------------------------------------
# Data sent by the client (id is NOT sent, it is auto-generated)
class StudentIn(BaseModel):
    name: str
    age: int
    course: str
    marks: float

# ------------------------------------------------------------
# 🏠 Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "FastAPI Student Management + MongoDB Atlas 🚀"}

# ------------------------------------------------------------
# ✅ 1. CREATE STUDENT   (POST /students)
# ------------------------------------------------------------
@app.post("/students")
def add_student(student: StudentIn):

    # Generate the next id (last id + 1, or 1 if the collection is empty)
    last = StudentDB.objects.order_by("-id").first()
    new_id = last.id + 1 if last else 1

    new_student = StudentDB(
        id=new_id,
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    new_student.save()

    return {
        "message": "Student added successfully"
    }

# ------------------------------------------------------------
# ✅ 2. READ ALL STUDENTS   (GET /students)
# ------------------------------------------------------------
@app.get("/students")
def get_all_students():

    students = StudentDB.objects()

    data = []

    for student in students:
        data.append({
            "id": student.id,
            "name": student.name,
            "age": student.age,
            "course": student.course,
            "marks": student.marks
        })

    return data

# ------------------------------------------------------------
# ✅ 3. READ SINGLE STUDENT   (GET /students/{id})
# ------------------------------------------------------------
@app.get("/students/{id}")
def get_student_by_id(id: int):

    student = StudentDB.objects(id=id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "id": student.id,
        "name": student.name,
        "age": student.age,
        "course": student.course,
        "marks": student.marks
    }

# ------------------------------------------------------------
# ✅ 4. UPDATE STUDENT   (PUT /students/{id})
# ------------------------------------------------------------
@app.put("/students/{id}")
def update_student(id: int, updated: StudentIn):

    student = StudentDB.objects(id=id).first()

    # Check whether the student exists before updating
    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.name = updated.name
    student.age = updated.age
    student.course = updated.course
    student.marks = updated.marks

    student.save()

    return {
        "message": "Student updated successfully"
    }

# ------------------------------------------------------------
# ✅ 5. DELETE STUDENT   (DELETE /students/{id})
# ------------------------------------------------------------
@app.delete("/students/{id}")
def delete_student(id: int):

    student = StudentDB.objects(id=id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.delete()

    return {
        "message": "Student deleted successfully"
    }
