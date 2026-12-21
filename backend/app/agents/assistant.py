"""The whole assistant for one question, as a LangGraph graph (ADR-009, ADR-033).

    guardrail ──► supervisor ──► profile | job_fit | contact
        └──► redirect (off topic or injection), no agent runs

Each node writes its stream events (docs/API.md) to the graph's custom stream as it goes, so the
visitor sees the answer while it is written. The state carries only what the routing needs.

The chat endpoint and the evals both run this, so what the evals score is what visitors get.
"""

from collections.abc import AsyncIterator, Mapping
from typing import NotRequired, Protocol, TypedDict

from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from app.agents.contact import ContactAgent
from app.agents.graph_stream import stream_events
from app.agents.guardrail import Guardrail, Verdict, redirect_events
from app.agents.job_fit import JobFitAgent, build_job_fit_prompt
from app.agents.profile_agent import ProfileAgent, build_system_prompt, read_policies
from app.agents.router import Route, Router
from app.config import Settings
from app.content.models import Content
from app.llm.chat import ChatModel, OpenAIChatModel
from app.llm.client import async_openai_client, openai_client
from app.llm.metered import MeteredModel, TokenSink
from app.llm.traced import TracedModel
from app.rag.embeddings import OpenAIEmbedder
from app.rag.search import PostgresDocumentSearch
from app.rag.traced import TracedSearch
from app.schemas.chat import ChatRequest, NodeEvent, StreamEvent


class Agent(Protocol):
    """An agent node: streams its whole answer, from its own `node` event to `done`."""

    def answer(self, request: ChatRequest) -> AsyncIterator[StreamEvent]: ...


class GraphState(TypedDict):
    request: ChatRequest
    verdict: NotRequired[Verdict]
    route: NotRequired[Route]


class Assistant:
    def __init__(self, guardrail: Guardrail, router: Router, agents: Mapping[Route, Agent]) -> None:
        if "profile" not in agents:
            msg = "the profile agent is the fallback route and must exist"
            raise ValueError(msg)
        self._guardrail = guardrail
        self._router = router
        self._agents = dict(agents)
        self._graph = self._build()

    async def answer(self, request: ChatRequest) -> AsyncIterator[StreamEvent]:
        state: GraphState = {"request": request}
        async for event in stream_events(self._graph, state):
            yield event

    def _build(self) -> CompiledStateGraph[GraphState, None, GraphState, GraphState]:
        graph = StateGraph(GraphState)
        graph.add_node("guardrail", self._guardrail_node)
        graph.add_node("supervisor", self._supervisor_node)
        for route, agent in self._agents.items():
            graph.add_node(route, _AgentNode(agent))
            graph.add_edge(route, END)
        graph.add_edge(START, "guardrail")
        graph.add_conditional_edges("guardrail", _after_guardrail, ["supervisor", END])
        graph.add_conditional_edges("supervisor", self._agent_for, list(self._agents))
        return graph.compile()

    async def _guardrail_node(self, state: GraphState) -> dict[str, object]:
        write = get_stream_writer()
        write(NodeEvent(node="guardrail"))
        verdict = await self._guardrail.check(state["request"])
        if verdict != "on_topic":
            for event in redirect_events(verdict, state["request"].locale):
                write(event)
        return {"verdict": verdict}

    async def _supervisor_node(self, state: GraphState) -> dict[str, object]:
        get_stream_writer()(NodeEvent(node="supervisor"))
        return {"route": await self._router.route(state["request"])}

    def _agent_for(self, state: GraphState) -> str:
        route = state.get("route", "profile")
        return route if route in self._agents else "profile"


def _after_guardrail(state: GraphState) -> str:
    return "supervisor" if state.get("verdict") == "on_topic" else END


class _AgentNode:
    """Runs an agent as a node, passing its events on to the stream."""

    def __init__(self, agent: Agent) -> None:
        self._agent = agent

    async def __call__(self, state: GraphState) -> dict[str, object]:
        write = get_stream_writer()
        async for event in self._agent.answer(state["request"]):
            write(event)
        return {}


def build_assistant(settings: Settings, content: Content, usage: TokenSink) -> Assistant:
    """The real assistant, from the settings. Tokens every model call uses go to `usage`."""
    if settings.openai_api_key is None or settings.database_url is None:
        msg = "OPENAI_API_KEY and DATABASE_URL must be set"
        raise RuntimeError(msg)
    client = async_openai_client(settings.openai_api_key)

    def model(name: str, model_id: str, max_tokens: int, reasoning: str) -> ChatModel:
        chat = OpenAIChatModel(client, model_id, max_tokens, reasoning)
        return MeteredModel(TracedModel(chat, name, model_id), usage)

    embedder = OpenAIEmbedder(openai_client(settings.openai_api_key), settings.embedding_model)
    guardrail = Guardrail(
        model(
            "guardrail",
            settings.guardrail_model,
            settings.guardrail_max_tokens,
            settings.guardrail_reasoning_effort,
        )
    )
    router = Router(
        model(
            "router",
            settings.router_model,
            settings.router_max_tokens,
            settings.router_reasoning_effort,
        )
    )
    policies = read_policies(settings.content_dir)
    search = TracedSearch(PostgresDocumentSearch(settings.database_url, embedder))
    prompt = build_system_prompt(
        content.profile, policies, settings.contact_email, settings.contact_phone
    )
    profile = ProfileAgent(
        model(
            "answer",
            settings.answer_model,
            settings.answer_max_tokens,
            settings.answer_reasoning_effort,
        ),
        search,
        prompt,
        settings.max_tool_rounds,
        settings.search_results,
    )
    job_fit = JobFitAgent(
        model(
            "job_fit",
            settings.job_fit_model,
            settings.job_fit_max_tokens,
            settings.job_fit_reasoning_effort,
        ),
        search,
        build_job_fit_prompt(content.profile, policies),
    )
    agents: dict[Route, Agent] = {"profile": profile, "job_fit": job_fit}
    # Without it, the profile agent answers contact requests, with his contact details (ADR-042)
    if settings.contact_messages:
        agents["contact"] = ContactAgent(
            model(
                "contact",
                settings.contact_model,
                settings.contact_max_tokens,
                settings.contact_reasoning_effort,
            )
        )
    return Assistant(guardrail, router, agents)
