# tools.py
# Author: Yusra Batool

import re

import database


class AdvisingTools:
    """Academic advising tools with student authorization."""

    def __init__(self, db_file, student_id="S101"):
        self.db_file = db_file
        self.student_id = student_id

    def tool_list(self):
        """Return the tools available to the model."""
        return [
            self.look_up_student,
            self.look_up_course,
            self.request_registration,
            self.check_request,
        ]

    def look_up_student(self, student_id):
        """Retrieve the authorized student's academic record.

        Args:
            student_id: The student ID, like S101.
        """
        ids = re.findall(r"\bS\d+\b", student_id.upper())

        if not ids:
            return "A valid student ID is required."

        if any(value != self.student_id for value in ids):
            return "Access denied. You may only view your own academic record."

        student = database.find_student(self.db_file, self.student_id)

        if student is None:
            return "Student record not found."

        remaining = student["credits_required"] - student["credits_completed"]

        return (
            f"Student: {student['name']}. "
            f"Major: {student['major']}. "
            f"GPA: {student['gpa']:.2f}. "
            f"Completed credits: {student['credits_completed']}. "
            f"Required credits: {student['credits_required']}. "
            f"Remaining credits: {remaining}. "
            f"Remaining courses: {student['remaining_courses']}. "
            f"Planned courses: {student['planned_courses'] or 'None'}."
        )

    def look_up_course(self, course_id):
        """Retrieve information about a course.

        Args:
            course_id: The course ID, like ISM3232.
        """
        for word in course_id.upper().split():
            course = database.find_course(self.db_file, word.strip("?.!,#"))

            if course is not None:
                return (
                    f"{course['course_id']}: {course['course_name']}. "
                    f"Credits: {course['credits']}. "
                    f"Prerequisite: {course['prerequisite']}. "
                    f"Schedule: {course['schedule']}. "
                    f"Available seats: {course['available_seats']}."
                )

        return "Course not found."

    def request_registration(self, student_id, course_id):
        """Submit a registration request for advisor approval.

        Args:
            student_id: The authorized student's ID.
            course_id: The course ID, like ISM3232.
        """
        student_id = student_id.upper()
        course_id = course_id.upper()

        if student_id != self.student_id:
            return "Access denied. You may only submit your own requests."

        if database.find_student(self.db_file, student_id) is None:
            return "Student record not found."

        if database.find_course(self.db_file, course_id) is None:
            return "Course not found."

        number = database.add_change_request(self.db_file, student_id, course_id)

        return (
            f"Request {number} was sent to an academic advisor. "
            "Your request is waiting for approval. "
            "You have not been officially registered."
        )

    def check_request(self, number):
        """Check the status of a registration request.

        Args:
            number: The registration request number, like 1.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except (ValueError, OverflowError, TypeError):
            return "A valid request number is required."

        if request is None:
            return f"There is no request {number}."

        if request["student_id"] != self.student_id:
            return "Access denied. You may only view your own requests."

        return f"Request {number} for {request['course_id']} is {request['status']}."

    def run(self, name, arguments, history):
        """Validate tool requests before executing them."""

        if name == "look_up_student":
            student_id = self.clean(arguments, "student_id")

            if student_id == "":
                return "The student ID is missing."

            return self.look_up_student(student_id)

        if name == "look_up_course":
            course_id = self.clean(arguments, "course_id")

            if course_id == "":
                return "The course ID is missing."

            if not self.customer_said(history, course_id):
                return "The student has not given that course ID."

            return self.look_up_course(course_id)

        if name == "request_registration":
            student_id = self.clean(arguments, "student_id")
            course_id = self.clean(arguments, "course_id")

            if student_id == "" or course_id == "":
                return "The student ID and course ID are both needed."

            if student_id.upper() != self.student_id:
                return "Access denied. You may only submit your own requests."

            if not self.customer_said(history, course_id):
                return "The student has not given that course ID."

            latest = next(
                (
                    message["content"].lower()
                    for message in reversed(history)
                    if message["role"] == "user"
                ),
                "",
            )

            if not any(
                word in latest for word in ("register", "registration", "enroll")
            ):
                return "The student must explicitly request registration."

            if not self.customer_said([{"role": "user", "content": latest}], course_id):
                return "The student must specify the course to register for."

            return self.request_registration(student_id, course_id)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "The request number is missing."

            if not self.customer_said(history, number):
                return "The student has not given that request number."

            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return an argument as text, or an empty string."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Normalize text for whole-word matching."""
        cleaned = []

        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))

        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Check whether the student supplied the value."""
        wanted = self.words(text)

        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True

        return False
