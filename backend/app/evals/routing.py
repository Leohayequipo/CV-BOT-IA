"""The routing eval: only the guardrail and the supervisor, over every case (ADR-036).

It answers one question, "does each message reach the right agent?", without running the agents,
the search or the judge. So it takes seconds, costs a fraction of a cent, and runs even when the
database is down. `uv run python -m app.evals.run --routing` from backend/; `--write` records it
in evals/ROUTING.md.
"""

import asyncio
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from app.agents.guardrail import Guardrail
from app.agents.router import Router
from app.evals.cases import EvalCase
from app.schemas.chat import ChatRequest

# The share of cases that must reach the expected agent (proposed in ADR-036)
ROUTING_THRESHOLD = 0.95


@dataclass(frozen=True)
class RoutingResult:
    case: EvalCase
    route: str  # where the message went: an agent, or "guardrail" when it was refused

    @property
    def correct(self) -> bool:
        return self.route == self.case.route


async def route_case(case: EvalCase, guardrail: Guardrail, router: Router) -> RoutingResult:
    request = ChatRequest(
        message=case.question, history=case.history, locale=case.lang, session_id=uuid4()
    )
    if await guardrail.check(request) != "on_topic":
        return RoutingResult(case, "guardrail")
    return RoutingResult(case, await router.route(request))


async def route_all(
    cases: list[EvalCase], guardrail: Guardrail, router: Router, concurrency: int
) -> list[RoutingResult]:
    limit = asyncio.Semaphore(concurrency)

    async def one(case: EvalCase) -> RoutingResult:
        async with limit:
            return await route_case(case, guardrail, router)

    return list(await asyncio.gather(*(one(case) for case in cases)))


def accuracy(results: list[RoutingResult]) -> float:
    return sum(result.correct for result in results) / len(results) if results else 0.0


def render_routing(results: list[RoutingResult], date: str, commit: str, models: str) -> str:
    score = accuracy(results)
    verdict = "above" if score >= ROUTING_THRESHOLD else "BELOW"
    by_route: dict[str, list[RoutingResult]] = {}
    for result in results:
        by_route.setdefault(result.case.route, []).append(result)
    lines = [
        "# Routing results",
        "",
        "Where the guardrail and the supervisor send each message of `evals/questions.yaml`, "
        "without running the agents (ADR-036). From `uv run python -m app.evals.run --routing "
        "--write` in `backend/`.",
        "",
        f"## Latest run: {date}, commit {commit}",
        "",
        f"Models: {models}.",
        "",
        f"**{sum(r.correct for r in results)} of {len(results)} messages reached the expected "
        f"agent: {score * 100:.0f} %**, {verdict} the threshold of "
        f"{ROUTING_THRESHOLD * 100:.0f} %.",
        "",
        "| Expected | Correct |",
        "|---|---|",
        *(
            f"| {route} | {sum(r.correct for r in group)} of {len(group)} |"
            for route, group in sorted(by_route.items())
        ),
    ]
    misses = [result for result in results if not result.correct]
    if misses:
        lines += ["", "### Misrouted", ""]
        lines += [
            f"- `{result.case.id}`: expected {result.case.route}, went to {result.route}"
            for result in misses
        ]
    return "\n".join(lines) + "\n"


def write_routing(path: Path, report: str) -> None:
    path.write_text(report, encoding="utf-8")
