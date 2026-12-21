import json

import pytest

from app.agents.job_fit import (
    ASK_FOR_OFFER,
    EVIDENCE_PER_REQUIREMENT,
    MAX_REQUIREMENTS,
    JobFitAgent,
)
from app.core.errors import UnusableReplyError, UpstreamUnavailableError
from app.llm.chat import ModelEvent, TextDelta
from app.rag.chunking import Chunk
from app.rag.retrieval import Hit
from app.schemas.cards import JobFitCard
from app.schemas.chat import (
    CardEvent,
    CitationEvent,
    DoneEvent,
    NodeEvent,
    StreamEvent,
    TokenEvent,
)
from tests.agents.conftest import TurnsModel, ask, collect

OFFER = "AI Engineer, remote. Requirements: Python, RAG, Kubernetes."
RAG_CHUNK = Chunk(
    id="rag-assistant#architecture",
    source_id="rag-assistant",
    title="RAG document assistant",
    section="Architecture",
    content="Hybrid retrieval with citations.",
)


class FakeSearch:
    def __init__(self, *hits: Hit) -> None:
        self._hits = list(hits)
        self.queries: list[tuple[str, int]] = []

    async def search(self, query: str, limit: int) -> list[Hit]:
        self.queries.append((query, limit))
        return self._hits


def reply(data: object) -> list[ModelEvent]:
    return [TextDelta(json.dumps(data))]


def extracted(*requirements: str, language: str = "en") -> list[ModelEvent]:
    return reply({"language": language, "title": "AI Engineer", "requirements": list(requirements)})


def assessed(
    *rows: tuple[str, str, str], summary: str = "Strong on AI [profile:skills]."
) -> list[ModelEvent]:
    return reply(
        {
            "summary": summary,
            "requirements": [
                {"requirement": name, "status": status, "evidence": evidence}
                for name, status, evidence in rows
            ],
        }
    )


def agent(model: TurnsModel, search: FakeSearch | None = None) -> JobFitAgent:
    return JobFitAgent(model, search or FakeSearch(), "ASSESS SYSTEM")


def card_of(events: list[StreamEvent]) -> JobFitCard:
    cards = [event.data for event in events if isinstance(event, CardEvent)]
    assert len(cards) == 1
    assert isinstance(cards[0], JobFitCard)
    return cards[0]


def text_of(events: list[StreamEvent]) -> str:
    return "".join(event.text for event in events if isinstance(event, TokenEvent))


async def test_an_offer_gets_a_cited_summary_then_the_report_card_then_a_next_step() -> None:
    model = TurnsModel(
        extracted("Python", "Kubernetes"),
        assessed(
            ("Python", "met", "He builds Python backends [profile:skills]."),
            ("Kubernetes", "missing", "Not in his profile."),
        ),
    )

    events = await collect(agent(model).answer(ask(OFFER)))

    assert isinstance(events[0], NodeEvent)
    assert events[0].node == "job_fit"
    assert text_of(events) == "Strong on AI [1]."
    card = card_of(events)
    assert card.title == "AI Engineer"
    assert [(row.status, row.evidence) for row in card.requirements] == [
        ("met", "He builds Python backends [1]."),
        ("missing", "Not in his profile."),
    ]
    assert isinstance(events[-1], DoneEvent)
    assert events[-1].suggestions == ["How can I contact him?"]


async def test_each_requirement_is_searched_and_the_documents_found_reach_the_assessment() -> None:
    model = TurnsModel(
        extracted("Python", "RAG"),
        assessed(("RAG", "met", "He built one [rag-assistant#architecture].")),
    )
    search = FakeSearch(Hit(chunk=RAG_CHUNK, score=1.0))

    events = await collect(agent(model, search).answer(ask(OFFER)))

    assert search.queries == [
        ("Python", EVIDENCE_PER_REQUIREMENT),
        ("RAG", EVIDENCE_PER_REQUIREMENT),
    ]
    assessment_request = model.requests[1][0][1]["content"]
    # The same chunk found twice is offered once
    assert assessment_request.count('<document id="rag-assistant#architecture">') == 1
    assert "1. Python\n2. RAG" in assessment_request
    citations = [event for event in events if isinstance(event, CitationEvent)]
    assert [citation.label for citation in citations] == [
        "Profile · Skills",
        "RAG document assistant · Architecture",
    ]


async def test_a_citation_reaches_the_stream_before_the_card_that_uses_it() -> None:
    model = TurnsModel(
        extracted("Python"),
        assessed(("Python", "met", "Listed [profile:skills]."), summary="A summary."),
    )

    events = await collect(agent(model).answer(ask(OFFER)))

    kinds = [type(event).__name__ for event in events]
    assert kinds.index("CitationEvent") < kinds.index("CardEvent")


async def test_a_source_id_the_analyst_was_not_given_is_dropped_from_the_card() -> None:
    model = TurnsModel(
        extracted("Go"),
        assessed(("Go", "met", "Ten years of Go [invented#source]."), summary="Summary."),
    )

    events = await collect(agent(model).answer(ask(OFFER)))

    assert card_of(events).requirements[0].evidence == "Ten years of Go ."
    assert not any(isinstance(event, CitationEvent) for event in events)


async def test_a_message_without_an_offer_gets_asked_for_one_in_the_visitor_language() -> None:
    model = TurnsModel(extracted(language="es"))
    search = FakeSearch()

    events = await collect(agent(model, search).answer(ask("¿Podés analizar una oferta?")))

    assert text_of(events) == ASK_FOR_OFFER["es"]
    assert not any(isinstance(event, CardEvent) for event in events)
    assert search.queries == []
    assert len(model.requests) == 1


async def test_the_report_follows_the_visitor_language_not_the_interface_one() -> None:
    model = TurnsModel(
        extracted("Python", language="es"),
        assessed(("Python", "met", "Lo usa a diario [profile:skills]."), summary="Encaja."),
    )

    events = await collect(agent(model).answer(ask(OFFER, locale="en")))

    assert "Write in Spanish" in model.requests[1][0][1]["content"]
    assert isinstance(events[-1], DoneEvent)
    assert events[-1].suggestions == ["¿Cómo puedo contactarlo?"]


async def test_the_offer_reaches_the_model_only_as_delimited_data() -> None:
    model = TurnsModel(extracted())

    await collect(agent(model).answer(ask(OFFER)))

    assert model.requests[0][0][1]["content"] == f"<user_message>\n{OFFER}\n</user_message>"


async def test_no_more_than_the_maximum_requirements_are_searched() -> None:
    many = [f"skill {number}" for number in range(MAX_REQUIREMENTS + 5)]
    model = TurnsModel(extracted(*many), assessed(summary="Summary."))
    search = FakeSearch()

    await collect(agent(model, search).answer(ask(OFFER)))

    assert len(search.queries) == MAX_REQUIREMENTS


@pytest.mark.parametrize(
    "bad_reply",
    [
        "I can't do that.",
        '{"summary": "Fine.", "requirements": [{"requirement": "Go", "status": "excellent", '
        '"evidence": "x"}]}',
    ],
)
async def test_an_assessment_that_is_not_the_report_asked_for_fails_as_unusable(
    bad_reply: str,
) -> None:
    model = TurnsModel(extracted("Go"), [TextDelta(bad_reply)])

    with pytest.raises(UnusableReplyError):
        await collect(agent(model).answer(ask(OFFER)))


async def test_a_search_failure_fails_the_analysis_before_the_assessment() -> None:
    class DownSearch:
        async def search(self, query: str, limit: int) -> list[Hit]:
            raise UpstreamUnavailableError

    model = TurnsModel(extracted("Python"))

    with pytest.raises(UpstreamUnavailableError):
        await collect(JobFitAgent(model, DownSearch(), "system").answer(ask(OFFER)))

    assert len(model.requests) == 1
