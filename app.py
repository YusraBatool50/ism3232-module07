# app.py
# Author: Yusra Batool

import streamlit as st

from agent import SupportChatbot
from database import (
    all_students,
    approve_request,
    create_tables,
    reject_request,
    student_names,
    students_by_major,
    update_student_gpa,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME, STUDENT_ID
from tools import AdvisingTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()

    return FallbackModel(
        OllamaModel(MODEL_NAME),
        KeywordModel(),
    )


def show(text):
    """Write text without interpreting dollar signs as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)

st.title("AI Academic Advising Assistant")

choice = st.sidebar.radio(
    "Model",
    [COURSE_MODEL, KEYWORDS_ONLY],
)

st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look things up but cannot file a registration request."
)


if "bot" not in st.session_state:
    tools = AdvisingTools(DB_FILE, STUDENT_ID)

    st.session_state.bot = SupportChatbot(
        "Academic Advising Assistant",
        INSTRUCTIONS,
        tools,
        KeywordModel(),
    )

bot = st.session_state.bot
bot.model = make_model(choice)


chat_tab, staff_tab = st.tabs(["Chat", "Staff"])


with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    user_message = st.chat_input(
        "Ask about academic progress, courses, or registration requests"
    )

    if user_message:
        with st.spinner("Academic Advising Assistant is thinking..."):
            bot.respond(user_message)

        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Registration Requests Waiting for Approval")

    waiting = waiting_requests(DB_FILE)

    if waiting == []:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]

        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: Student {request['student_id']} "
            f"requests registration for {request['course_id']}"
        )

        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()

        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Student Records")
    st.dataframe(all_students(DB_FILE))

    st.subheader("Students by Major")
    st.dataframe(students_by_major(DB_FILE))

    st.subheader("Update Student GPA")

    with st.form("update_gpa"):
        students = student_names(DB_FILE)

        student = st.selectbox(
            "Student",
            students,
            format_func=lambda s: f"{s['name']} ({s['student_id']})",
        )

        gpa = st.number_input(
            "New GPA",
            min_value=0.0,
            max_value=4.0,
            step=0.01,
            format="%.2f",
        )

        if st.form_submit_button("Save"):
            update_student_gpa(
                DB_FILE,
                student["student_id"],
                gpa,
            )

            st.session_state.notice = (
                f"{student['name']}'s GPA has been updated to {gpa:.2f}."
            )

            st.rerun()
