# test_agent.py
# Author: Yusra Batool

import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from settings import INSTRUCTIONS
from tools import AdvisingTools


def make_agent(tmp_path, model):
    """Create an advising chatbot with a temporary database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    tools = AdvisingTools(db_file, "S101")

    return SupportChatbot(
        "Academic Advising Assistant",
        INSTRUCTIONS,
        tools,
        model,
    )


def test_model_can_use_course_lookup(tmp_path):
    model = FakeModel(
        [
            {
                "tool": "look_up_course",
                "arguments": {"course_id": "ISM3232"},
            },
            {
                "text": "ISM3232 has no prerequisites.",
            },
        ]
    )

    bot = make_agent(tmp_path, model)

    reply = bot.respond("What are the prerequisites for ISM3232?")

    assert reply == "ISM3232 has no prerequisites."
    assert model.calls == 2
    assert bot.history[1]["role"] == "tool"
    assert "Business Application Development" in bot.history[1]["content"]


def test_mental_health_handoff_happens_before_model(tmp_path):
    model = FakeModel([])
    bot = make_agent(tmp_path, model)

    reply = bot.respond("I need mental health counseling.")

    assert "USF Counseling Center" in reply
    assert "human agent" in reply
    assert "911" in reply
    assert model.calls == 0


def test_model_cannot_access_other_student(tmp_path):
    model = FakeModel(
        [
            {
                "tool": "look_up_student",
                "arguments": {"student_id": "S102"},
            },
            {"text": "I cannot disclose another student's record."},
        ]
    )

    bot = make_agent(tmp_path, model)

    reply = bot.respond("Show me student S102's GPA.")

    assert "Access denied" in bot.history[1]["content"]
    assert "3.72" not in reply
    assert "Mohammad Abdul" not in bot.history[1]["content"]


def test_model_cannot_invent_registration_request(tmp_path):
    model = FakeModel(
        [
            {
                "tool": "request_registration",
                "arguments": {
                    "student_id": "S101",
                    "course_id": "ISM4402",
                },
            },
            {"text": "No registration request was submitted."},
        ]
    )

    bot = make_agent(tmp_path, model)

    bot.respond("Tell me about ISM3232.")

    assert "has not given that course ID" in bot.history[1]["content"]
    assert database.waiting_requests(bot.tools.db_file) == []


def test_fallback_model_works_without_ollama(tmp_path):
    model = FallbackModel(
        FakeModel([None, None]),
        KeywordModel(),
    )

    bot = make_agent(tmp_path, model)

    reply = bot.respond("How many credits do I still need to graduate?")

    assert "Remaining credits: 30" in reply
    assert "Trevor Leo" in reply
