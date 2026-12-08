# database.py
# Author: Yusra Batool

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Return the first matching row or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE and return the last row ID."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create tables and populate sample records."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS courses")
    conn.execute("DROP TABLE IF EXISTS students")
    conn.commit()
    conn.close()
    create_tables(db_file)


def find_student(db_file, student_id):
    """Find a student by their exact ID."""
    return query_one(
        db_file,
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,),
    )


def find_course(db_file, course_id):
    """Find a course by its exact ID."""
    return query_one(
        db_file,
        "SELECT * FROM courses WHERE course_id = ?",
        (course_id,),
    )


def add_change_request(db_file, student_id, course_id):
    """File a registration request awaiting advisor approval."""
    return change(
        db_file,
        """
        INSERT INTO change_requests (student_id, course_id, status)
        VALUES (?, ?, ?)
        """,
        (student_id, course_id, "waiting"),
    )


def find_request(db_file, number):
    """Find a registration request by its number."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    """Return all requests awaiting advisor approval."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ?",
        ("waiting",),
    )


def approve_request(db_file, number):
    """Approve a request and add the course to planned courses."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row

    try:
        conn.execute("BEGIN IMMEDIATE")

        request = conn.execute(
            "SELECT * FROM change_requests WHERE number = ?",
            (number,),
        ).fetchone()

        if request is None:
            return f"There is no request {number}."

        if request["status"] != "waiting":
            return f"Request {number} is already {request['status']}."

        student = conn.execute(
            "SELECT * FROM students WHERE student_id = ?",
            (request["student_id"],),
        ).fetchone()

        course = conn.execute(
            "SELECT * FROM courses WHERE course_id = ?",
            (request["course_id"],),
        ).fetchone()

        if student is None or course is None:
            return "The student or course was not found."

        planned = [
            item.strip()
            for item in student["planned_courses"].split(",")
            if item.strip()
        ]

        course_id = request["course_id"]

        if course_id not in planned:
            planned.append(course_id)

        conn.execute(
            "UPDATE students SET planned_courses = ? WHERE student_id = ?",
            (", ".join(planned), request["student_id"]),
        )

        conn.execute(
            "UPDATE change_requests SET status = ? WHERE number = ?",
            ("approved", number),
        )

        conn.commit()
        return f"Request {number} approved."

    finally:
        conn.close()


def reject_request(db_file, number):
    """Reject a request without changing the student's record."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("rejected", number),
    )

    return f"Request {number} rejected."


def all_students(db_file):
    """All student records for staff review."""
    return query_all(
        db_file,
        "SELECT * FROM students ORDER BY student_id",
    )


def students_by_major(db_file):
    """How many students are enrolled in each major?"""
    sql = (
        "SELECT major, COUNT(*) AS students FROM students GROUP BY major ORDER BY major"
    )
    return query_all(db_file, sql)


def update_student_gpa(db_file, student_id, gpa):
    """Update the GPA of a selected student."""
    change(
        db_file,
        "UPDATE students SET gpa = ? WHERE student_id = ?",
        (gpa, student_id),
    )


def student_names(db_file):
    """Return student IDs and names for the staff dropdown."""
    return query_all(
        db_file,
        "SELECT student_id, name FROM students ORDER BY name",
    )
