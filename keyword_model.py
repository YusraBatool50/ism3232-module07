# keyword_model.py
# Author: Yusra Batool

import re

from settings import STUDENT_ID


class KeywordModel:
    """A rule-based model that works without Ollama."""

    def decide(self, instructions, history, tools):

        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()

        student_ids = re.findall(r"\bS\d+\b", text.upper())
        student_id = student_ids[0] if student_ids else STUDENT_ID

        course_ids = re.findall(r"\b[A-Z]{3}\d{4}\b", text.upper())

        if course_ids:
            return {
                "tool": "look_up_course",
                "arguments": {"course_id": last["content"]},
            }

        if any(
            word in text
            for word in (
                "gpa",
                "credits",
                "graduate",
                "graduation",
                "progress",
                "major",
                "student",
                "remaining",
                "planned",
                "requirements",
            )
        ):
            return {
                "tool": "look_up_student",
                "arguments": {"student_id": student_id},
            }

        if "hello" in text or text.strip() == "hi":
            return {"text": "Hello! How can I help with your academic planning?"}

        return {
            "text": (
                "I can help you check academic progress and course "
                "information. Please contact an academic advisor "
                "for additional assistance."
            )
        }
