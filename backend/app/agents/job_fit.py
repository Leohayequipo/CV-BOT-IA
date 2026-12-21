"""The job-fit analyst: a pasted offer, its requirements, evidence for each, an honest report.

A subgraph of its own (ADR-034), because the task takes steps that the profile agent's single
loop doesn't:

    extract ──► search ──► assess          (writes the summary, then the job-fit card)
       └──► ask_for_offer                   (the message held no offer)

The model reads and writes JSON at both ends, and the code checks it: the card's statuses are
always one of three values, and every citation in it points to a source the analyst was given.
"""

import asyncio
from collections.abc import AsyncIterator
from typing import Literal, NotRequired, Protocol, TypedDict

from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel, Field

from app.agents.citations import CitationStream
from app.agents.graph_stream import stream_events
from app.agents.profile_context import render_profile
from app.agents.sources import chunk_source, profile_sources
from app.content.models import Locale, Profile
from app.llm.chat import ChatModel
from app.llm.structured import complete, parse_json_reply
from app.prompts import render_prompt
from app.rag.retrieval import Hit
from app.schemas.cards import JobFitCard, Requirement
from app.schemas.chat import (
    CardEvent,
    ChatRequest,
    CitationEvent,
    DoneEvent,
    NodeEvent,
    StreamEvent,
    TokenEvent,
)

MAX_REQUIREMENTS = 10
# Sections searched per requirement; a requirement is narrow, so a couple are enough
EVIDENCE_PER_REQUIREMENT = 2

ASK_FOR_OFFER: dict[Locale, str] = {
    "en": "Paste the job description in the box below. I'll put together a report with the "
    "requirements he meets, the evidence from his CV for each one and what he's missing, "
    "without exaggerating.",
    "es": "Pegá la descripción del puesto en el cuadro de abajo. Te armo un informe con los "
    "requisitos que cumple, la evidencia de su CV para cada uno y lo que le falta, sin "
    "exagerar.",
}
# After a report, the natural next step is to write to him
NEXT_STEP: dict[Locale, list[str]] = {
    "en": ["How can I contact him?"],
    "es": ["¿Cómo puedo contactarlo?"],
}
_LANGUAGE_NAMES: dict[Locale, str] = {"en": "English", "es": "Spanish (Rioplatense, voseo)"}


class DocumentSearch(Protocol):
    async def search(self, query: str, limit: int) -> list[Hit]: ...


class Offer(BaseModel):
    """What the extract step read from the visitor's message."""

    language: Locale = "en"
    title: str = ""
    requirements: list[str] = Field(default_factory=list)


class Assessment(BaseModel):
    """What the assess step wrote; the evidence still holds source ids, not numbers."""

    summary: str
    requirements: list[Requirement]


class JobFitState(TypedDict):
    request: ChatRequest
    offer: NotRequired[Offer]
    hits: NotRequired[list[Hit]]


def build_job_fit_prompt(profile: Profile, policies: str) -> str:
    """Stable for every request, so it is cached like the profile agent's."""
    return render_prompt("job_fit_assess", policies=policies, profile=render_profile(profile))


class JobFitAgent:
    def __init__(self, model: ChatModel, search: DocumentSearch, system_prompt: str) -> None:
        self._model = model
        self._search = search
        self._system_prompt = system_prompt
        self._extract_prompt = render_prompt("job_fit_extract")
        self._graph = self._build()

    async def answer(self, request: ChatRequest) -> AsyncIterator[StreamEvent]:
        yield NodeEvent(node="job_fit")
        state: JobFitState = {"request": request}
        async for event in stream_events(self._graph, state):
            yield event

    def _build(self) -> CompiledStateGraph[JobFitState, None, JobFitState, JobFitState]:
        graph = StateGraph(JobFitState)
        graph.add_node("extract", self._extract)
        graph.add_node("ask_for_offer", self._ask_for_offer)
        graph.add_node("search", self._search_evidence)
        graph.add_node("assess", self._assess)
        graph.add_edge(START, "extract")
        graph.add_conditional_edges("extract", _after_extract, ["search", "ask_for_offer"])
        graph.add_edge("search", "assess")
        graph.add_edge("assess", END)
        graph.add_edge("ask_for_offer", END)
        return graph.compile()

    async def _extract(self, state: JobFitState) -> dict[str, object]:
        message = state["request"].message
        reply = await complete(
            self._model,
            [
                {"role": "system", "content": self._extract_prompt},
                {"role": "user", "content": f"<user_message>\n{message}\n</user_message>"},
            ],
        )
        offer = parse_json_reply(reply, Offer)
        requirements = [item.strip() for item in offer.requirements if item.strip()]
        return {"offer": offer.model_copy(update={"requirements": requirements[:MAX_REQUIREMENTS]})}

    async def _ask_for_offer(self, state: JobFitState) -> dict[str, object]:
        write = get_stream_writer()
        write(TokenEvent(text=ASK_FOR_OFFER[_language(state)]))
        write(DoneEvent(suggestions=[]))
        return {}

    async def _search_evidence(self, state: JobFitState) -> dict[str, object]:
        requirements = state["offer"].requirements
        results = await asyncio.gather(
            *(self._search.search(item, EVIDENCE_PER_REQUIREMENT) for item in requirements)
        )
        unique = {hit.chunk.id: hit for hits in results for hit in hits}
        return {"hits": list(unique.values())}

    async def _assess(self, state: JobFitState) -> dict[str, object]:
        offer, hits = state["offer"], state.get("hits", [])
        language = _language(state)
        reply = await complete(
            self._model,
            [
                {"role": "system", "content": self._system_prompt},
                {"role": "user", "content": _assess_request(offer, hits, language)},
            ],
        )
        assessment = parse_json_reply(reply, Assessment)

        sources = profile_sources() | {hit.chunk.id: chunk_source(hit.chunk) for hit in hits}
        citations = CitationStream(sources)
        write = get_stream_writer()
        for event in [*citations.feed(assessment.summary), *citations.flush()]:
            write(event)
        rows: list[Requirement] = []
        for row in assessment.requirements[:MAX_REQUIREMENTS]:
            evidence, new_citations = _cited(citations, row.evidence)
            for citation in new_citations:  # a citation goes out before the card that uses it
                write(citation)
            rows.append(row.model_copy(update={"evidence": evidence}))
        write(CardEvent.of(JobFitCard(title=offer.title, requirements=rows)))
        write(DoneEvent(suggestions=NEXT_STEP[language]))
        return {}


def _after_extract(state: JobFitState) -> Literal["search", "ask_for_offer"]:
    return "search" if state["offer"].requirements else "ask_for_offer"


def _language(state: JobFitState) -> Locale:
    offer = state.get("offer")
    return offer.language if offer else state["request"].locale


def _assess_request(offer: Offer, hits: list[Hit], language: Locale) -> str:
    requirements = "\n".join(
        f"{number}. {item}" for number, item in enumerate(offer.requirements, 1)
    )
    documents = "\n\n".join(
        f'<document id="{hit.chunk.id}">\n{hit.chunk.text}\n</document>' for hit in hits
    )
    return (
        f"Write in {_LANGUAGE_NAMES[language]}.\n\n"
        f"<offer_title>\n{offer.title}\n</offer_title>\n\n"
        f"<requirements>\n{requirements}\n</requirements>\n\n"
        f"<documents>\n{documents or 'No documents found.'}\n</documents>"
    )


def _cited(citations: CitationStream, text: str) -> tuple[str, list[CitationEvent]]:
    """A card text with its source ids numbered, and the citations it cites for the first time."""
    events = [*citations.feed(text), *citations.flush()]
    numbered = "".join(event.text for event in events if isinstance(event, TokenEvent))
    return numbered, [event for event in events if isinstance(event, CitationEvent)]
