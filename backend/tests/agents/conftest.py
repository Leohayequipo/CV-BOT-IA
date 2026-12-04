"""Fakes shared by the agent tests. None of them calls a real model."""

from collections.abc import AsyncIterator
from uuid import uuid4

from app.content.models import Locale
from app.core.errors import UpstreamUnavailableError
from app.llm.chat import Message, ModelEvent, TextDelta
from app.schemas.chat import ChatRequest, HistoryMessage, StreamEvent


class WordModel:
    """Answers every call with the same text, as the one-word classifiers do."""

    def __init__(self, word: str) -> None:
        self._word = word
        self.calls = 0

    async def stream(
        self, messages: list[Message], tools: list[Message]
    ) -> AsyncIterator[ModelEvent]:
        self.calls += 1
        yield TextDelta(self._word)


class TurnsModel:
    """Plays one scripted turn per call and records what it was sent."""

    def __init__(self, *turns: list[ModelEvent]) -> None:
        self._turns = list(turns)
        self.requests: list[tuple[list[Message], list[Message]]] = []

    async def stream(
        self, messages: list[Message], tools: list[Message]
    ) -> AsyncIterator[ModelEvent]:
        self.requests.append((list(messages), tools))
        for event in self._turns.pop(0):
            yield event


def ask(
    message: str, history: list[HistoryMessage] | None = None, locale: Locale = "en"
) -> ChatRequest:
    return ChatRequest(message=message, history=history or [], locale=locale, session_id=uuid4())


async def collect(stream: AsyncIterator[StreamEvent]) -> list[StreamEvent]:
    return [event async for event in stream]


class DownModel:
    """A provider that is down: every call fails as the real client reports it."""

    async def stream(
        self, messages: list[Message], tools: list[Message]
    ) -> AsyncIterator[ModelEvent]:
        raise UpstreamUnavailableError
        yield  # pragma: no cover - makes this an async generator
