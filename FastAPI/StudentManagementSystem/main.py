'''
=================================================================================================================================
 ---------------------------------------------🎓 Project Title: Student Management System------------------------------------
 ----------------------------------Basic CRUD API using FastAPI + Python list----------------------------------------------------
=================================================================================================================================
 ▶ How to run:
    1. py -m pip install fastapi uvicorn
    2. py -m uvicorn main:app --reload
    3. Open Swagger UI → http://127.0.0.1:8000/docs
'''
'''
=================================================================================================================================
 📦 Import Required Libraries
=================================================================================================================================
'''
from fastapi import FastAPI, HTTPException, Body

'''
=================================================================================================================================
 🟢 Create FastAPI Application
=================================================================================================================================
 📝 Task:
1. Create a basic FastAPI application.
2. Run the server successfully.
'''
app = FastAPI()

# Temporary storage using a Python list
students = []

# Used to generate a unique id for every new student
next_id = 1

'''
=================================================================================================================================
 🟢 Create API - Add Student
=================================================================================================================================
 📝 Task:
1. Endpoint → POST /students
2. Store the student in the list
3. Return {"message": "Student added successfully"}
'''


@app.post("/students")
def add_student(name: str = Body(...), age: int = Body(...), course: str = Body(...), marks: float = Body(...)):
    global next_id

    students.append({
        "id": next_id,
        "name": name,
        "age": age,
        "course": course,
        "marks": marks
    })
    next_id += 1

    return {"message": "Student added successfully"}


'''
=================================================================================================================================
 🟡 Create API - Get All Students
=================================================================================================================================
 📝 Task:
1. Endpoint → GET /students
2. Return all student records
'''


@app.get("/students")
def get_all_students():
    return students


'''
=================================================================================================================================
 🟡 Create API - Get Student By ID
=================================================================================================================================
 📝 Task:
1. Endpoint → GET /students/{id}
2. Return the student with the given id
'''


@app.get("/students/{id}")
def get_student_by_id(id: int):
    for student in students:
        if student["id"] == id:
            return student

    raise HTTPException(status_code=404, detail="Student not found")


'''
=================================================================================================================================
 🔴 Create API - Update Student
=================================================================================================================================
 📝 Task:
1. Endpoint → PUT /students/{id}
2. Update: name, age, course, marks
'''


@app.put("/students/{id}")
def update_student(id: int, name: str = Body(...), age: int = Body(...), course: str = Body(...), marks: float = Body(...)):
    for student in students:
        if student["id"] == id:
            student["name"] = name
            student["age"] = age
            student["course"] = course
            student["marks"] = marks
            return {"message": "Student updated successfully"}

    raise HTTPException(status_code=404, detail="Student not found")


'''
=================================================================================================================================
 🔴 Create API - Delete Student
=================================================================================================================================
 📝 Task:
1. Endpoint → DELETE /students/{id}
2. Return {"message": "Student deleted successfully"}
'''


@app.delete("/students/{id}")
def delete_student(id: int):
    for student in students:
        if student["id"] == id:
            students.remove(student)
            return {"message": "Student deleted successfully"}

    raise HTTPException(status_code=404, detail="Student not found")


'''
================================================================================================================
-----------------------------------------------------THE END----------------------------------------------------
================================================================================================================
'''
