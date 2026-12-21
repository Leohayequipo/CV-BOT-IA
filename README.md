# CV-BOT-IA

A chat-first CV: recruiters ask an AI assistant about Leonardo Mannanice's experience and get answers grounded in his CV, with a citation for every fact. It also checks a pasted job offer against his profile, honestly.

> **Live:** <https://leohayequipo.github.io>. The first answer after a quiet spell takes a little longer, while the API wakes up.

![The site: profile card, the chat answering "What is ServiME?" with a cited source, and shortcuts](docs/readme/hero.png)

## Quick start

With [uv](https://docs.astral.sh/uv/) and Node 26, in a POSIX shell (Git Bash on Windows). The API answers from scripted, true answers, so no key is needed:

```bash
git clone https://github.com/Leohayequipo/CV-BOT-IA && cd CV-BOT-IA
(cd backend && uv sync && CHAT_MODE=mock uv run uvicorn app.main:app --port 8001) &
cd frontend && npm ci && npm run dev
```

Then open <http://localhost:5180>. [Run locally](#run-locally) explains the real assistant, which needs an OpenAI key and a database.

## How it works

```mermaid
flowchart LR
  site["Site: React, Vite, Tailwind<br/>static, on GitHub Pages"]
  subgraph api["API: FastAPI and LangGraph, on Railway"]
    guardrail["Guardrail<br/>rules, then a small model"]
    supervisor["Supervisor<br/>one-word router"]
    profile["Profile agent<br/>RAG with citations"]
    jobfit["Job-fit analyst<br/>extract, search, assess"]
    contact["Contact agent<br/>fills a card to confirm"]
    guardrail -->|on topic| supervisor
    supervisor --> profile
    supervisor --> jobfit
    supervisor -.->|off until email is set up| contact
  end
  site -->|"POST /chat, streamed as SSE"| guardrail
  site -->|"POST /contact, on the visitor's click"| api
  profile --> db[("Supabase Postgres<br/>pgvector and full-text search")]
  jobfit --> db
  api -.-> openai["OpenAI models<br/>and embeddings"]
  api -.-> langfuse["Langfuse traces"]
```

Every message passes the guardrail first: obvious attacks are stopped by rules at no cost, a small model classifies the rest, and a refusal is fixed text. The supervisor sends what passes to one of three agents, each with its own prompt, tools and risk. The profile agent answers from Leonardo's profile, which sits in a cached prompt, and from his case studies, found by hybrid search; a citation it invents is dropped before the visitor sees it. The job-fit analyst turns an offer into requirements, searches evidence for each, and returns a report the code checks. The contact agent can only fill a summary card: the email goes out when the visitor presses Send, so no prompt can trigger it. It stays off until an email provider is set up; meanwhile the profile agent gives his email address and LinkedIn (ADR-042).

## Key decisions

Each one is argued, with the alternatives, in [DECISIONS.md](docs/DECISIONS.md):

- **Multi-agent only where tasks differ** (ADR-009, ADR-033): a LangGraph graph with a guardrail, a router and three agents, each testable with fake models.
- **Grounded answers with checked citations** (ADR-007, ADR-025, ADR-026): the profile in a cached prompt, case studies through hybrid search, and every citation validated against what was retrieved.
- **No side effect without a person's click** (ADR-021, ADR-035): a stateless API, and the only email waits for the visitor's confirmation.
- **Evals as part of the product** (ADR-031, ADR-036): 52 recruiter questions graded by a judge with a written rubric, plus a routing check that runs in seconds.
- **Security reviewed against OWASP** (ADR-028, ADR-029, ADR-039): an injection suite, rate limits and a daily token budget, a build-time CSP. The checklist is [SECURITY.md](docs/SECURITY.md).
- **Design before code** (ADR-014, ADR-017): every screen was designed and approved first; [DESIGN.md](docs/DESIGN.md) is the spec, and visual regression tests guard it (ADR-038).

## Quality, measured

| What | Result |
|---|---|
| Full eval run ([RESULTS.md](evals/RESULTS.md), 2026-12-21) | 45 of 53 cases pass every check; fact recall 94 %, faithfulness 100 %, policy compliance 97 %, routing 100 %. Most failures leave out one fact of a long list; the score moves a little between runs |
| Routing check ([ROUTING.md](evals/ROUTING.md), 2026-12-04) | 52 of 52 messages reach the expected agent |
| Tests | Backend unit, API and graph tests with fake models; frontend unit and integration tests; Playwright end-to-end and visual regression in CI |
| Lighthouse | 100 in all four categories, on mobile and desktop (step 4.12) |

## Repository layout

| Folder | What lives there |
|---|---|
| `frontend/` | The site: React, Vite, TypeScript and Tailwind, built into static files and published on GitHub Pages with `npm run publish:site` (ADR-043) |
| `backend/` | The API and the AI agents: Python, FastAPI and LangGraph, deployed to Railway |
| `content/` | Facts about Leonardo: profile, policies and case studies. Both the site and the assistant read them |
| `evals/` | Recruiter questions with the facts a good answer must contain, used to measure the assistant |
| `docs/` | The [roadmap](docs/ROADMAP.md), the [decisions](docs/DECISIONS.md), the [design](docs/DESIGN.md) and the [API contract](docs/API.md) |

Both apps live in one repository so that the API contract, the content and the code that uses them change together, in one reviewed pull request. Each app still deploys to its own host (ADR-002 and ADR-005 in [the decisions](docs/DECISIONS.md)).

## Run locally

Both apps use fixed ports away from the usual defaults (8001 instead of 8000, 5180 instead of 5173), so they can run next to other local projects.

### Backend

It needs [uv](https://docs.astral.sh/uv/), which installs the right Python by itself.

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8001
```

Then open <http://localhost:8001/health>, or <http://localhost:8001/docs> for the interactive API docs.

`POST /chat` answers with the real assistant, so `backend/.env` needs `OPENAI_API_KEY` and `DATABASE_URL` (copy `.env.example`); without them the API refuses to start. To work on the site without spending tokens, set `CHAT_MODE=mock` in `backend/.env`: the API then answers from scripts built from `content/` (ADR-022, ADR-032):

- questions about ServiME, his experience or his stack get their cards;
- a pasted job offer (400 characters or more) gets the job-fit report of the approved design;
- asking to leave him a message shows a sample summary to confirm, and `POST /contact` accepts it without sending anything;
- salary, start dates and unrelated topics get their redirect.

In mock mode these messages force the cases a real model can't produce on demand. `mock: fail` and `mock: limit` also work as the message of `POST /contact`.

| Message | Answer |
|---|---|
| `mock: slow` | The usual answer, five times slower, to try the stop button |
| `mock: long` | Every role and project, with a citation each |
| `mock: fail` | A few words, then an `upstream_unavailable` error event |
| `mock: limit` | `429` with `Retry-After`, before any event |

To run the API as Railway does, in its container (ADR-040), from the repository root:

```bash
docker build -f backend/Dockerfile -t cv-bot-api .
docker run --rm -p 8001:8001 -e CHAT_MODE=mock cv-bot-api
```

### Frontend

It needs Node 26, the version in `frontend/.nvmrc`.

```bash
cd frontend
npm install
cp .env.example .env   # optional: a placeholder phone number shows the WhatsApp link
npm run dev
```

Then open <http://localhost:5180>. The chat talks to the backend, so keep it running too. The real phone number and the CV address reach the site only from the deploy's configuration (ADR-016).

### Content

Facts about Leonardo live in `content/` (ADR-015). The site reads a JSON copy of the profile, so after changing `content/profile.yaml`, export it again and commit both files (ADR-023):

```bash
cd backend
uv run python -m app.content.export
```

A test fails until the copy matches the profile.

### Evals

The assistant is scored on the recruiter questions in `evals/questions.yaml`. From `backend/` (needs the keys in `.env`; a run costs a few cents):

```bash
uv run python -m app.evals.run              # print the scores
uv run python -m app.evals.run --write      # also record the run in evals/RESULTS.md
uv run python -m app.evals.run --only servime,email-address
uv run python -m app.evals.run --routing    # only where each message goes, in seconds (ADR-036)
```

`evals/RESULTS.md` holds the latest run and the history; see ADR-031 for how a case is scored. `evals/ROUTING.md` holds the latest routing check.

### Search index

The assistant retrieves from the case studies, which live as chunks in Postgres with pgvector (ADR-008, ADR-025). With `DATABASE_URL` and `OPENAI_API_KEY` in `backend/.env`, bring the index up to date after changing a case study:

```bash
cd backend
uv run python -m app.rag.ingest
```

It embeds only the sections that changed, so running it again costs nothing. CI does the same on every change to `content/case-studies/`, once both secrets exist in the repository settings.

### Commit hooks

[pre-commit](https://pre-commit.com) checks every commit before it enters the history. It formats and lints the files that changed, and blocks leaked secrets with gitleaks. When `content/` or `evals/` change, it also blocks phone numbers and email addresses that must not be published. Set it up once per clone, after installing both apps:

```bash
uv tool install pre-commit
pre-commit install
```

### Checks

The same commands CI runs:

```bash
cd backend
uv run ruff format --check . && uv run ruff check . && uv run mypy . && uv run pytest

cd ../frontend
npm run format:check && npm run lint && npm run typecheck && npm run test -- --run && npm run build

# End-to-end: starts the backend in mock mode and the built site, then drives Chromium
npx playwright install chromium   # once
npm run e2e

# After an intended visual change: retake the screenshots on Linux, as CI compares them (needs Docker)
npm run e2e:visual:update
```
