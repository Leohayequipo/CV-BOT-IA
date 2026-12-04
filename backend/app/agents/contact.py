"""The contact agent: collects a message for Leonardo and shows it to the visitor to confirm.

It has no way to send anything. Its only tool, `show_contact_summary`, puts the details on the
contact_summary card, and the email goes out only when the visitor presses Send there, through
POST /contact (ADR-021). A prompt injection can at most fill a card that the visitor sees.

The details are checked with the same rules as POST /contact, so a card the visitor can send is
never refused afterwards: a bad email goes back to the model, which asks the visitor again.
"""

import json
from collections.abc import AsyncIterator

from pydantic import ValidationError

from app.content.models import Locale
from app.llm.chat import ChatModel, Message, TextDelta, ToolCall, ToolCalls, assistant_turn
from app.prompts import render_prompt
from app.schemas.cards import ContactSummaryCard
from app.schemas.chat import CardEvent, ChatRequest, DoneEvent, NodeEvent, StreamEvent, TokenEvent
from app.schemas.contact import ContactDetails

# Two tries to get valid details, then the model must answer in words
MAX_TOOL_ROUNDS = 2

SHOW_CONTACT_SUMMARY: Message = {
    "type": "function",
    "function": {
        "name": "show_contact_summary",
        "description": (
            "Show the visitor a summary of their message for Leonardo, with buttons to send or "
            "correct it. Call it once you have their name, email and message. It sends nothing."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "The visitor's name"},
                "company": {"type": "string", "description": "Their company, or empty"},
                "email": {"type": "string", "description": "Where Leonardo can reply"},
                "message": {"type": "string", "description": "What they want to tell him"},
            },
            "required": ["name", "company", "email", "message"],
        },
    },
}

# The card's buttons, as the site labels them in each interface language
_BUTTONS: dict[Locale, tuple[str, str]] = {
    "en": ("Send message", "Correct"),
    "es": ("Enviar mensaje", "Corregir"),
}


def shown(locale: Locale) -> str:
    """The tool's result once the card is ready: what the model says next."""
    send, correct = _BUTTONS[locale]
    return (
        f"The summary is on screen with the buttons '{send}' and '{correct}'; nothing has been "
        f"sent. In one short sentence, in the visitor's language, ask them to check it and press "
        f"'{send}', or '{correct}' to change something. Use the button names exactly as written."
    )


class ContactAgent:
    def __init__(self, model: ChatModel) -> None:
        self._model = model
        self._system_prompt = render_prompt("contact_agent")

    async def answer(self, request: ChatRequest) -> AsyncIterator[StreamEvent]:
        yield NodeEvent(node="contact")
        messages: list[Message] = [
            {"role": "system", "content": self._system_prompt},
            *({"role": item.role, "content": item.content} for item in request.history),
            {"role": "user", "content": f"<user_message>\n{request.message}\n</user_message>"},
        ]
        card: ContactSummaryCard | None = None

        for round_number in range(MAX_TOOL_ROUNDS + 1):
            # Once the card is ready, or the tries are spent, the model can only write
            offer_tool = card is None and round_number < MAX_TOOL_ROUNDS
            calls: list[ToolCall] = []
            text = ""
            async for event in self._model.stream(
                messages, [SHOW_CONTACT_SUMMARY] if offer_tool else []
            ):
                if isinstance(event, TextDelta):
                    text += event.text
                    yield TokenEvent(text=event.text)
                elif isinstance(event, ToolCalls):
                    calls = event.calls
            if not calls:
                break
            messages.append(assistant_turn(text, calls))
            for call in calls:
                details, result = _check(call, request.locale)
                if details is not None and card is None:
                    card = ContactSummaryCard(**details.model_dump())
                messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

        # The card follows the text (docs/API.md)
        if card is not None:
            yield CardEvent.of(card)
        yield DoneEvent(suggestions=[])


def _check(call: ToolCall, locale: Locale) -> tuple[ContactDetails | None, str]:
    """The details of a call and what to tell the model: shown, or what to ask again."""
    if call.name != SHOW_CONTACT_SUMMARY["function"]["name"]:
        return None, f"Unknown tool: {call.name}"
    try:
        return ContactDetails.model_validate(json.loads(call.arguments)), shown(locale)
    except json.JSONDecodeError:
        return None, "Invalid arguments: send the name, company, email and message as JSON."
    except ValidationError as error:
        fields = sorted({str(problem["loc"][0]) for problem in error.errors() if problem["loc"]})
        return None, (
            f"Not shown: check {', '.join(fields) or 'the details'} (a real email address, a "
            "name, and a message of up to 2,000 characters). Ask the visitor for it."
        )
