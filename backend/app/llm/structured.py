"""Replies the code reads rather than the visitor: the model writes JSON, Pydantic checks it."""

from pydantic import BaseModel, ValidationError

from app.core.errors import UnusableReplyError
from app.llm.chat import ChatModel, Message, TextDelta


async def complete(model: ChatModel, messages: list[Message]) -> str:
    """The model's whole text, for a reply that is read at once instead of streamed."""
    text = ""
    async for event in model.stream(messages, []):
        if isinstance(event, TextDelta):
            text += event.text
    return text


def parse_json_reply[T: BaseModel](text: str, shape: type[T]) -> T:
    """The JSON object in a reply, even inside a code fence, checked against `shape`."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        msg = f"no JSON object in the reply: {text[:80]!r}"
        raise UnusableReplyError(msg)
    try:
        return shape.model_validate_json(text[start : end + 1])
    except ValidationError as error:
        msg = f"the reply doesn't fit {shape.__name__}: {error.error_count()} problems"
        raise UnusableReplyError(msg) from error
