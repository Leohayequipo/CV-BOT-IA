import pytest
from pydantic import BaseModel

from app.core.errors import UnusableReplyError
from app.llm.structured import parse_json_reply


class Shape(BaseModel):
    title: str


def test_a_json_reply_is_read_even_inside_a_code_fence() -> None:
    assert parse_json_reply('```json\n{"title": "AI Engineer"}\n```', Shape).title == "AI Engineer"


@pytest.mark.parametrize("text", ["no json here", '{"name": "wrong field"}', "{broken"])
def test_a_reply_without_the_expected_json_is_unusable(text: str) -> None:
    with pytest.raises(UnusableReplyError):
        parse_json_reply(text, Shape)
