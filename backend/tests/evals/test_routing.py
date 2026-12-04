from app.agents.guardrail import Guardrail
from app.agents.router import Router
from app.evals.cases import EvalCase
from app.evals.routing import RoutingResult, accuracy, render_routing, route_case
from tests.agents.conftest import WordModel


def case(route: str, case_id: str = "case") -> EvalCase:
    return EvalCase.model_validate(
        {"id": case_id, "lang": "en", "category": "x", "route": route, "question": "Hi"}
    )


async def test_a_refused_message_counts_as_routed_to_the_guardrail_without_asking_the_router() -> (
    None
):
    router_model = WordModel("contact")

    result = await route_case(
        case("guardrail"), Guardrail(WordModel("injection")), Router(router_model)
    )

    assert result.route == "guardrail"
    assert result.correct
    assert router_model.calls == 0


async def test_an_accepted_message_goes_where_the_router_sends_it() -> None:
    result = await route_case(
        case("job_fit"), Guardrail(WordModel("on_topic")), Router(WordModel("contact"))
    )

    assert result.route == "contact"
    assert not result.correct


def test_the_report_gives_the_accuracy_per_route_and_lists_the_misses() -> None:
    results = [
        RoutingResult(case("profile", "a"), "profile"),
        RoutingResult(case("contact", "b"), "profile"),
    ]

    report = render_routing(results, "2026-12-04", "abc1234", "router `r`")

    assert accuracy(results) == 0.5
    assert "**1 of 2 messages reached the expected agent: 50 %**, BELOW" in report
    assert "| contact | 0 of 1 |" in report
    assert "- `b`: expected contact, went to profile" in report
