"""The real graph behind POST /chat, with fake models: what the site receives for each agent.

These are the journeys of step 6.4. The site already renders these events (Phase 4); here the
backend proves it sends them in the contract's order, from the agents instead of the mock.
"""

import json
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.agents.assistant import Assistant
from app.agents.contact import ContactAgent
from app.agents.guardrail import Guardrail
from app.agents.job_fit import JobFitAgent
from app.agents.router import Router
from app.api import chat as chat_module
from app.config import Settings
from app.llm.chat import TextDelta, ToolCall, ToolCalls
from tests.agents.conftest import TurnsModel, WordModel
from tests.api.test_live_chat import body, events_of, live_app

CONTACT = {
    "name": "Laura Gómez",
    "company": "Example Ltd",
    "email": "laura.gomez@example.com",
    "message": "I'd like to arrange an interview.",
}


class NoSearch:
    async def search(self, query: str, limit: int) -> list[Any]:
        return []


def graph_with(route: str, contact: TurnsModel, job_fit: TurnsModel) -> Assistant:
    return Assistant(
        Guardrail(WordModel("on_topic")),
        Router(WordModel(route)),
        {
            "profile": ContactAgent(TurnsModel()),  # never reached in these tests
            "contact": ContactAgent(contact),
            "job_fit": JobFitAgent(job_fit, NoSearch(), "system"),
        },
    )


def serve(monkeypatch: pytest.MonkeyPatch, settings: Settings, assistant: Assistant) -> FastAPI:
    monkeypatch.setattr(chat_module, "build_assistant", lambda *_: assistant)
    return live_app(settings)


async def test_a_contact_request_streams_the_summary_card_that_post_contact_accepts(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    contact_model = TurnsModel(
        [ToolCalls([ToolCall("call-1", "show_contact_summary", json.dumps(CONTACT))])],
        [TextDelta("Check it and press Send message.")],
    )
    app = serve(monkeypatch, settings, graph_with("contact", contact_model, TurnsModel()))

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        streamed = await client.post("/chat", json=body("Laura, laura.gomez@example.com"))
        events = events_of(streamed.text)
        card = next(data for name, data in events if name == "card")
        sent = await client.post(
            "/contact", json=card["data"] | {"session_id": body()["session_id"]}
        )

    assert [data["node"] for name, data in events if name == "node"] == [
        "guardrail",
        "supervisor",
        "contact",
    ]
    assert [name for name, _ in events][-3:] == ["token", "card", "done"]
    assert card == {"type": "contact_summary", "data": CONTACT}
    assert sent.status_code == 202


async def test_a_job_offer_streams_the_summary_its_citations_and_the_report_card(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    offer = {"language": "en", "title": "AI Engineer", "requirements": ["Python"]}
    report = {
        "summary": "Strong on Python [profile:skills].",
        "requirements": [
            {"requirement": "Python", "status": "met", "evidence": "Listed [profile:skills]."}
        ],
    }
    job_fit_model = TurnsModel([TextDelta(json.dumps(offer))], [TextDelta(json.dumps(report))])
    app = serve(monkeypatch, settings, graph_with("job_fit", TurnsModel(), job_fit_model))

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        events = events_of((await client.post("/chat", json=body("AI Engineer: Python"))).text)

    names = [name for name, _ in events]
    assert [data for name, data in events if name == "node"][-1] == {"node": "job_fit"}
    # The text with its citation first, then the card, then done (docs/API.md)
    assert names[-2:] == ["card", "done"]
    assert names.index("citation") < names.index("card")
    text = "".join(data["text"] for name, data in events if name == "token")
    assert text == "Strong on Python [1]."
    card = events[-2][1]
    assert card["type"] == "job_fit"
    assert card["data"]["requirements"][0]["evidence"] == "Listed [1]."
    assert events[-1][1] == {"suggestions": ["How can I contact him?"]}
