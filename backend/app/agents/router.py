"""The supervisor: picks the agent that answers a message the guardrail let through.

A small model reads the message and the last turns, and answers one word. The history matters
here: "Laura, from Acme" means nothing alone, but after the contact agent asked for a name it
continues that conversation (ADR-033).
"""

from typing import Literal

from app.llm.chat import ChatModel, Message, TextDelta
from app.prompts import render_prompt
from app.schemas.chat import ChatRequest

Route = Literal["profile", "job_fit", "contact"]
ROUTES: tuple[Route, ...] = ("profile", "job_fit", "contact")

# The router needs the start of a long message (a pasted offer says what it is early on) and
# enough history to see which agent asked the last question
MODEL_MAX_CHARS = 2000
HISTORY_TURNS = 4
HISTORY_TURN_CHARS = 500


class Router:
    def __init__(self, model: ChatModel) -> None:
        self._model = model
        self._system = render_prompt("router")

    async def route(self, request: ChatRequest) -> Route:
        text = ""
        async for event in self._model.stream(self._messages(request), []):
            if isinstance(event, TextDelta):
                text += event.text
        return parse_route(text)

    def _messages(self, request: ChatRequest) -> list[Message]:
        turns = "\n".join(
            f"{turn.role}: {turn.content[:HISTORY_TURN_CHARS]}"
            for turn in request.history[-HISTORY_TURNS:]
        )
        context = f"<history>\n{turns}\n</history>\n\n" if turns else ""
        message = request.message[:MODEL_MAX_CHARS]
        return [
            {"role": "system", "content": self._system},
            {"role": "user", "content": f"{context}<user_message>\n{message}\n</user_message>"},
        ]


def parse_route(text: str) -> Route:
    """The model's word as a route. Anything else goes to the profile agent, the safe default:
    it answers under the policies, has no side effects and can point to the other agents."""
    word = text.strip().lower().strip(".")
    return next((route for route in ROUTES if route == word), "profile")
