# test_database.py
# Author: Yusra Batool

import database


def make_db(tmp_path):
    """Create a fresh database for each test."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)

    students = database.all_students(db_file)
    courses = database.query_all(db_file, "SELECT * FROM courses")

    assert len(students) == 10
    assert len(courses) == 6


def test_find_student_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    student = database.find_student(db_file, "S107")

    assert student["name"] == "Yusra Batool"
    assert student["gpa"] == 4.0
    assert database.find_student(db_file, "S10") is None
    assert database.find_student(db_file, "S999") is None


def test_sql_in_student_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    result = database.find_student(db_file, "S101' OR '1'='1")

    assert result is None
    assert len(database.all_students(db_file)) == 10


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "S101", "ISM3232")

    request = database.find_request(db_file, number)

    assert number == 1
    assert request["student_id"] == "S101"
    assert request["course_id"] == "ISM3232"
    assert request["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 1
    assert database.find_student(db_file, "S101")["planned_courses"] == ""


def test_approve_adds_course_once(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "S101", "ISM3232")

    assert database.approve_request(db_file, number) == "Request 1 approved."

    student = database.find_student(db_file, "S101")

    assert student["planned_courses"] == "ISM3232"
    assert database.find_request(db_file, number)["status"] == "approved"

    assert database.approve_request(db_file, number) == "Request 1 is already approved."

    assert database.find_student(db_file, "S101")["planned_courses"] == "ISM3232"
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "S101", "ISM3232")

    original = database.find_student(db_file, "S101")

    assert database.reject_request(db_file, number) == "Request 1 rejected."
    assert database.find_student(db_file, "S101") == original
    assert database.find_request(db_file, number)["status"] == "rejected"

    assert database.approve_request(db_file, number) == "Request 1 is already rejected."

    assert database.find_student(db_file, "S101") == original
    assert database.waiting_requests(db_file) == []


def test_students_by_major_counts_students(tmp_path):
    db_file = make_db(tmp_path)
    report = database.students_by_major(db_file)

    assert report == [
        {"major": "Business Analytics", "students": 5},
        {"major": "Finance", "students": 3},
        {"major": "Marketing", "students": 2},
    ]


def test_update_student_gpa(tmp_path):
    db_file = make_db(tmp_path)

    database.update_student_gpa(db_file, "S101", 3.80)

    assert database.find_student(db_file, "S101")["gpa"] == 3.80


def test_update_student_gpa_leaves_other_students_unchanged(tmp_path):
    db_file = make_db(tmp_path)

    database.update_student_gpa(db_file, "S101", 3.80)

    assert database.find_student(db_file, "S102")["gpa"] == 3.72
