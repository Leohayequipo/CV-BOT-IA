import pytest

from app.agents.router import MODEL_MAX_CHARS, Router, parse_route
from app.llm.chat import TextDelta
from app.schemas.chat import HistoryMessage
from tests.agents.conftest import TurnsModel, WordModel, ask


@pytest.mark.parametrize("word", ["profile", "job_fit", "contact"])
async def test_the_router_returns_the_route_the_model_names(word: str) -> None:
    assert await Router(WordModel(word)).route(ask("anything")) == word


@pytest.mark.parametrize("text", [" Contact.\n", "JOB_FIT"])
def test_a_route_is_read_regardless_of_case_spaces_and_a_final_period(text: str) -> None:
    assert parse_route(text) in ("contact", "job_fit")


@pytest.mark.parametrize("text", ["", "send_email", "contact the recruiter", "profile, maybe"])
def test_anything_but_one_route_word_falls_back_to_the_profile_agent(text: str) -> None:
    assert parse_route(text) == "profile"


async def test_the_router_sees_the_recent_history_as_delimited_data() -> None:
    model = TurnsModel([TextDelta("contact")])
    history = [
        HistoryMessage(role="user", content="I'd like to talk to him"),
        HistoryMessage(role="assistant", content="Sure. What is your name?"),
    ]

    await Router(model).route(ask("Laura, from Acme", history))

    system, user = model.requests[0][0]
    assert "profile, job_fit or contact" in system["content"]
    assert "<history>\nuser: I'd like to talk to him\nassistant: Sure." in user["content"]
    assert "<user_message>\nLaura, from Acme\n</user_message>" in user["content"]


async def test_the_router_reads_only_the_start_of_a_long_message() -> None:
    model = TurnsModel([TextDelta("job_fit")])

    await Router(model).route(ask("x" * (MODEL_MAX_CHARS + 500)))

    user = model.requests[0][0][1]["content"]
    assert user.count("x") == MODEL_MAX_CHARS
