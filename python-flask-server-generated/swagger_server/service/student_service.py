from tinydb import TinyDB, Query
from swagger_server.models.student import Student
from swagger_server.models.grade_record import GradeRecord

db = TinyDB('db.json')
students_table = db.table('students')


def add(body):
    """Add a new student to the database."""
    # Auto-generate student_id if not provided
    if body.student_id is None:
        all_students = students_table.all()
        body.student_id = max((s['student_id'] for s in all_students), default=0) + 1

    student_dict = body.to_dict()

    StudentQuery = Query()
    if students_table.search(StudentQuery.student_id == body.student_id):
        return 'Student already exists', 409

    students_table.insert(student_dict)
    return body.student_id, 200


def get(student_id):
    """Get a student by ID."""
    StudentQuery = Query()
    results = students_table.search(StudentQuery.student_id == int(student_id))

    if not results:
        return 'Student not found', 404

    student_data = results[0]
    grade_records = [
        GradeRecord(subject_name=gr['subject_name'], grade=gr['grade'])
        for gr in student_data.get('grade_records') or []
    ]
    student = Student(
        student_id=student_data['student_id'],
        first_name=student_data['first_name'],
        last_name=student_data['last_name'],
        grade_records=grade_records
    )
    return student, 200


def delete(student_id):
    """Delete a student by ID."""
    StudentQuery = Query()
    results = students_table.search(StudentQuery.student_id == int(student_id))

    if not results:
        return 'Student not found', 404

    students_table.remove(StudentQuery.student_id == int(student_id))
    return 'Student deleted', 200
