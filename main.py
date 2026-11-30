# main.py
# Author: Yusra Batool

import database
from agent import SupportChatbot
from keyword_model import KeywordModel
from settings import DB_FILE, INSTRUCTIONS, STUDENT_ID
from tools import AdvisingTools

model = KeywordModel()


def review_requests():
    """Allow an academic advisor to approve or reject pending requests."""
    print("\n--- Academic Advisor Review ---")

    requests = database.waiting_requests(DB_FILE)

    if not requests:
        print("No pending registration requests.")

    for request in requests:
        number = request["number"]

        print(f"\nRequest #{number}")
        print(f"Student: {request['student_id']}")
        print(f"Course: {request['course_id']}")
        print(f"Status: {request['status']}")

        while True:
            decision = input("Approve request? (yes/no): ").strip().lower()

            if decision == "yes":
                print(database.approve_request(DB_FILE, number))
                break

            if decision == "no":
                print(database.reject_request(DB_FILE, number))
                break

            print("Please enter yes or no.")


def show_students():
    """Display student records for staff review."""
    print("\n--- Student Records ---")

    for student in database.all_students(DB_FILE):
        planned = student["planned_courses"] or "None"

        print(
            f"{student['student_id']} | "
            f"{student['name']} | "
            f"GPA: {student['gpa']:.2f} | "
            f"Planned courses: {planned}"
        )


def main():
    database.create_tables(DB_FILE)

    tools = AdvisingTools(DB_FILE, STUDENT_ID)

    model = KeywordModel()

    bot = SupportChatbot(
        "Academic Advising Assistant",
        INSTRUCTIONS,
        tools,
        model,
    )

    print("--- AI Academic Advising Assistant ---")
    print(f"Student session: {STUDENT_ID}")
    print("Type a message, or type quit to stop.")

    while True:
        message = input("\nYou: ").strip()

        if message.lower() == "quit":
            break

        if not message:
            continue

        print(f"AdvisorBot: {bot.respond(message)}")

    review_requests()
    show_students()


if __name__ == "__main__":
    main()
