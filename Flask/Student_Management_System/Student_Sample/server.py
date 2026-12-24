from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# In-memory storage for our Student records
students = []
current_id = 1

@app.route('/api/students', methods=['GET'])
def get_students():
    """Retrieve all current students."""
    return jsonify(students)

@app.route('/api/students', methods=['POST'])
def add_student():
    """Add a new student to our list."""
    global current_id
    data = request.get_json()

    if not data or not data.get('name') or not data.get('course') or data.get('age') is None or data.get('marks') is None:
        return jsonify({'error': 'Name, age, course and marks are required'}), 400

    student = {
        'id': current_id,
        'name': data.get('name'),
        'age': data.get('age'),
        'course': data.get('course'),
        'marks': data.get('marks')
    }
    students.append(student)
    current_id += 1

    return jsonify(student), 201

@app.route('/api/students/<int:student_id>', methods=['PUT', 'PATCH'])
def update_student(student_id):
    """Update a student's name, age, course or marks."""
    global students
    data = request.get_json()
    for student in students:
        if student['id'] == student_id:
            if 'name' in data:
                student['name'] = data['name']
            if 'age' in data:
                student['age'] = data['age']
            if 'course' in data:
                student['course'] = data['course']
            if 'marks' in data:
                student['marks'] = data['marks']
            return jsonify(student)
    return jsonify({'error': 'Student not found'}), 404

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student by ID."""
    global students
    students = [s for s in students if s['id'] != student_id]
    return '', 204

if __name__ == '__main__':
    # Running API server on port 5000
    app.run(port=5000, debug=True)
