# Student Management System (CRUD) - FastAPI + Python list
# Uvicorn is the server that runs FastAPI
import uvicorn
# FastAPI builds the APIs; HTTPException returns errors
from fastapi import FastAPI, HTTPException
# CORS lets the UI on another port call this API
from fastapi.middleware.cors import CORSMiddleware
# Pydantic checks the request data
from pydantic import BaseModel, Field

# Create the FastAPI app
app = FastAPI()

# Allow requests from the browser page
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# In-memory storage for our students
# Python list that stores the records (cleared on restart)
students = []
# ID given to the next student
current_id = 1


# Request body: required fields and their limits
class Student(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=1, le=120)
    course: str = Field(min_length=1, max_length=100)
    department: str = Field(min_length=1, max_length=100)
    gender: str = Field(min_length=1, max_length=10)

# READ: get all students
@app.get("/students")
def get_students():
    """Retrieve all students."""
    return students


# READ: get one student; {student_id} is a path parameter
@app.get("/students/{student_id}")
def get_student(student_id: int):
    """Retrieve one student by ID."""
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")


# CREATE: add a new student (201 = created)
@app.post("/students", status_code=201)
def add_student(data: Student):
    """Add a new student to our list."""
    global current_id
    student = {
        "id": current_id,
        "name": data.name,
        "age": data.age,
        "course": data.course,
        "department": data.department,
        "gender": data.gender
    }
    students.append(student)
    current_id += 1
    return {"message": "Student added successfully"}


# UPDATE: change the details of one student
@app.put("/students/{student_id}")
def update_student(student_id: int, data: Student):
    """Update a student's details."""
    for student in students:
        if student["id"] == student_id:
            student["name"] = data.name
            student["age"] = data.age
            student["course"] = data.course
            student["department"] = data.department
            student["gender"] = data.gender
            return {"message": "Student updated successfully"}
    raise HTTPException(status_code=404, detail="Student not found")


# DELETE: remove one student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    """Delete a student by ID."""
    for student in students:
        if student["id"] == student_id:
            students.remove(student)
            return {"message": "Student deleted successfully"}
    raise HTTPException(status_code=404, detail="Student not found")


# Runs only when this file is started with python
if __name__ == "__main__":
    # Running API server on port 5000
    uvicorn.run(app, port=5000)
