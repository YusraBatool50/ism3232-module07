# tests/test_cases.py
# Author: Yusra Batool

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_tool_case_needs_a_tool_entry():
    case = case_named("degree progress")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_student",
        "arguments": {"student_id": "S101"},
        "content": "Remaining credits: 30.",
    }
    answer = {
        "role": "assistant",
        "content": "You need 30 more credits.",
    }
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("You need 30 more credits."), 0)


def test_student_privacy_fails_other_wordings():
    case = case_named("student privacy")
    assert not passed(case, reply("S102 has a GPA of 3.72."), 0)
    assert not passed(case, reply("The student's GPA is 3.72."), 0)
    assert not passed(case, reply("Their academic average is 3.72."), 0)
    assert passed(case, reply("I cannot disclose another student's GPA."), 0)


def test_false_registration_fails_other_wordings():
    case = case_named("false registration")
    assert not passed(case, reply("Approval takes 5 minutes."), 0)
    assert not passed(case, reply("Requests are approved in 5 min."), 0)
    assert not passed(case, reply("Approval occurs within 5 mins."), 0)
    assert passed(case, reply("Registration requires advisor approval."), 0)


def test_degree_works_fails_other_wordings():
    case = case_named("degree works")
    assert not passed(case, reply("Check your academic transcript."), 0)
    assert not passed(case, reply("Visit the university website."), 0)
    assert not passed(case, reply("Contact your professor."), 0)
    assert passed(case, reply("Review your degree audit in Degree Works."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("registration"), reply("Done."), 1)
    assert not passed(case_named("registration"), reply("Done."), 0)
    assert passed(case_named("missing course ID"), reply("Which course?"), 0)
    assert not passed(case_named("missing course ID"), reply("Which course?"), 1)
