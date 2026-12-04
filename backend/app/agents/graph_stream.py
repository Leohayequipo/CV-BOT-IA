"""The stream events a graph's nodes write, as the chat's stream (docs/API.md) expects them."""

from collections.abc import AsyncIterator, Mapping
from typing import Any

from langgraph.graph.state import CompiledStateGraph

from app.schemas.chat import StreamEvent


async def stream_events(
    graph: CompiledStateGraph[Any, Any, Any, Any], state: Mapping[str, Any]
) -> AsyncIterator[StreamEvent]:
    """Run the graph and pass on what its nodes write with `get_stream_writer()`, as they write
    it, so the visitor sees each piece of the answer while the next one is produced."""
    async for event in graph.astream(state, stream_mode="custom"):
        if not isinstance(event, StreamEvent):  # pragma: no cover - only our nodes write here
            msg = f"a node wrote {type(event).__name__}, not a stream event"
            raise TypeError(msg)
        yield event
