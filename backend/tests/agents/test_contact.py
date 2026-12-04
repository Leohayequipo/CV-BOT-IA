import json

from app.agents.contact import MAX_TOOL_ROUNDS, SHOW_CONTACT_SUMMARY, ContactAgent
from app.llm.chat import ModelEvent, TextDelta, ToolCall, ToolCalls
from app.schemas.cards import ContactSummaryCard
from app.schemas.chat import (
    CardEvent,
    DoneEvent,
    HistoryMessage,
    NodeEvent,
    StreamEvent,
    TokenEvent,
)
from tests.agents.conftest import TurnsModel, ask, collect

DETAILS = {
    "name": "Laura Gómez",
    "company": "Example Ltd",
    "email": "laura.gomez@example.com",
    "message": "I'd like to arrange an interview.",
}


def summary_call(details: dict[str, str] | str, name: str = "show_contact_summary") -> ToolCalls:
    arguments = details if isinstance(details, str) else json.dumps(details)
    return ToolCalls([ToolCall("call-1", name, arguments)])


def said(text: str) -> list[ModelEvent]:
    return [TextDelta(text)]


def cards(events: list[StreamEvent]) -> list[ContactSummaryCard]:
    return [
        event.data
        for event in events
        if isinstance(event, CardEvent) and isinstance(event.data, ContactSummaryCard)
    ]


def text_of(events: list[StreamEvent]) -> str:
    return "".join(event.text for event in events if isinstance(event, TokenEvent))


def tool_results(model: TurnsModel) -> list[str]:
    last_request = model.requests[-1][0]
    return [message["content"] for message in last_request if message["role"] == "tool"]


async def test_missing_details_are_asked_for_and_no_card_is_shown() -> None:
    model = TurnsModel(said("Sure. What are your name and email?"))

    events = await collect(ContactAgent(model).answer(ask("I'd like to talk to him")))

    assert isinstance(events[0], NodeEvent)
    assert events[0].node == "contact"
    assert text_of(events) == "Sure. What are your name and email?"
    assert cards(events) == []
    assert isinstance(events[-1], DoneEvent)


async def test_complete_details_become_the_summary_card_after_the_text() -> None:
    model = TurnsModel([summary_call(DETAILS)], said("Check it and press Send message."))

    events = await collect(ContactAgent(model).answer(ask("Laura, laura.gomez@example.com")))

    assert cards(events) == [ContactSummaryCard(**DETAILS)]
    kinds = [type(event).__name__ for event in events]
    assert kinds == ["NodeEvent", "TokenEvent", "CardEvent", "DoneEvent"]


async def test_once_the_card_is_ready_the_model_names_the_buttons_of_the_interface() -> None:
    model = TurnsModel([summary_call(DETAILS)], said("Revisalo."))

    await collect(ContactAgent(model).answer(ask("Soy Laura", locale="es")))

    (result,) = tool_results(model)
    assert "'Enviar mensaje'" in result
    assert "nothing has been sent" in result
    # The model can only write now: the card is ready
    assert model.requests[-1][1] == []


async def test_an_invalid_email_goes_back_to_the_model_and_no_card_is_shown() -> None:
    model = TurnsModel(
        [summary_call(DETAILS | {"email": "laura@example"})],
        said("Could you check your email address?"),
    )

    events = await collect(ContactAgent(model).answer(ask("Laura, laura@example")))

    assert cards(events) == []
    (result,) = tool_results(model)
    assert result.startswith("Not shown: check email")
    assert text_of(events) == "Could you check your email address?"


async def test_arguments_that_are_not_json_are_refused_without_a_card() -> None:
    model = TurnsModel([summary_call("{broken")], said("Let me ask again."))

    events = await collect(ContactAgent(model).answer(ask("Laura")))

    assert cards(events) == []
    assert tool_results(model)[0].startswith("Invalid arguments")


async def test_after_the_tries_are_spent_the_model_must_answer_in_words() -> None:
    bad: list[ModelEvent] = [summary_call(DETAILS | {"name": ""})]
    model = TurnsModel(*([bad] * MAX_TOOL_ROUNDS), said("Please tell me your name."))

    events = await collect(ContactAgent(model).answer(ask("hi")))

    assert [tools for _, tools in model.requests] == [[SHOW_CONTACT_SUMMARY]] * MAX_TOOL_ROUNDS + [
        []
    ]
    assert cards(events) == []


async def test_an_unknown_tool_shows_nothing() -> None:
    model = TurnsModel([summary_call(DETAILS, name="send_email")], said("Okay."))

    events = await collect(ContactAgent(model).answer(ask("send it")))

    assert cards(events) == []
    assert tool_results(model) == ["Unknown tool: send_email"]


async def test_the_details_given_in_earlier_turns_reach_the_model() -> None:
    model = TurnsModel(said("What would you like to tell him?"))
    history = [
        HistoryMessage(role="user", content="I'm Laura, laura.gomez@example.com"),
        HistoryMessage(role="assistant", content="Thanks! And your message?"),
    ]

    await collect(ContactAgent(model).answer(ask("Change the company to Acme", history)))

    sent = model.requests[0][0]
    assert [message["role"] for message in sent] == ["system", "user", "assistant", "user"]
    assert sent[1]["content"] == "I'm Laura, laura.gomez@example.com"
    assert sent[-1]["content"] == "<user_message>\nChange the company to Acme\n</user_message>"
