# agent.py
# Author: Yusra Batool

HANDOFF_WORDS = (
    "counseling",
    "counselling",
    "mental health",
    "depression",
    "depressed",
    "suicide",
    "suicidal",
    "self-harm",
    "self harm",
    "anxiety",
    "panic attack",
    "hurt myself",
    "kill myself",
    "mental health crisis",
    "timelycare",
)
MAX_TOOL_ROUNDS = 3


class SupportChatbot:
    """A support chatbot. The model decides. The toolbox checks every tool request."""

    def __init__(self, name, instructions, tools, model):
        """Set up one chatbot with its own name, instructions, tools, model, and history."""
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def respond(self, user_message):
        """Record the user's message, choose a reply, record it, and return it."""
        self.history.append({"role": "user", "content": user_message})
        reply = self.choose_reply(user_message)
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def choose_reply(self, user_message):
        if self.needs_human(user_message.lower()):
            return (
                "USF offers several mental health and emotional well-being "
                "resources to support students. You do not have to navigate "
                "these challenges alone.\n\n"
                "**If you are in immediate danger, call 911.**\n\n"
                "**USF Counseling Center**\n\n"
                "A human agent, such as a licensed mental health professional "
                "at the Counseling Center, can provide personalized support "
                "through in-person or virtual counseling.\n\n"
                "- Phone: (813) 974-2831\n"
                "- Location: Student Services Building, SVC 2124, Tampa campus\n"
                "- Hours: Monday-Friday, 8 AM-5 PM\n"
                "- After-hours crisis support: Call (813) 974-2831 "
                "and press option 3.\n"
                "- Website: https://www.usf.edu/student-affairs/counseling-center/\n\n"
                "**TimelyCare**\n\n"
                "Currently enrolled USF students can access free virtual "
                "mental health support through TimelyCare, including "
                "24/7 on-demand emotional support and scheduled counseling.\n\n"
                "Learn more: https://www.usf.edu/student-affairs/"
                "counseling-center/what-we-do/timelycare.aspx\n\n"
                "I can assist with academic advising, but a qualified "
                "mental health professional is best equipped to support "
                "your mental health needs."
            )
        return self.model_reply()

    def needs_human(self, text):
        """Return True if the message is about something a person must handle."""
        for word in HANDOFF_WORDS:
            if word in text:
                return True
        return False

    def model_reply(self):
        """Ask the model. Run each tool it asks for, then ask again, up to a limit."""
        rounds = 0
        while rounds < MAX_TOOL_ROUNDS:
            tool_list = self.tools.tool_list()
            decision = self.model.decide(self.instructions, self.history, tool_list)
            if decision is None:
                return "Sorry, I can't answer that right now. Please try again in a moment."
            if "text" in decision:
                return decision["text"]
            name = decision["tool"]
            arguments = decision["arguments"]
            result = self.tools.run(name, arguments, self.history)
            self.history.append(
                {
                    "role": "tool",
                    "tool_name": name,
                    "arguments": arguments,
                    "content": result,
                }
            )
            rounds += 1
        return "Sorry, I couldn't finish that. Please contact an academic advisor."

    def count_user_messages(self):
        """Return how many messages the user has sent so far."""
        count = 0
        for message in self.history:
            if message["role"] == "user":
                count += 1
        return count
