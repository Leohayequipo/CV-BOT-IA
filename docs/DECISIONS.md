# Decisions

Why CV-BOT-IA is built the way it is. Each entry records one decision, the alternatives considered and the trade-offs accepted, so a reviewer can judge the reasoning and not just the result.

**How this log works**

- Entries are numbered and dated. Accepted entries are not rewritten: to change a decision, add a new entry and mark the old one `Superseded by ADR-0XX`.
- A new framework, service or provider needs an entry here before it enters the code. Day-to-day tooling (linters, formatters, test runners) is defined in the [quality standards](../.claude/skills/quality-standards/SKILL.md).

## Summary

| ADR | Decision |
|---|---|
| 001 | Chat-first CV instead of a classic portfolio |
| 002 | Two services in a monorepo, not microservices |
| 003 | React + Vite static site, not Next.js |
| 004 | Python and FastAPI for the backend |
| 005 | Frontend on Hostinger, backend on Railway |
| 006 | Claude as the LLM, with a model per kind of task (superseded by 019) |
| 007 | Two-tier context: profile in the prompt, case studies through RAG |
| 008 | Postgres with pgvector on Supabase, with hybrid search |
| 009 | Multi-agent graph with LangGraph |
| 010 | Evals and tracing as part of the product |
| 011 | The assistant speaks about Leonardo in the third person |
| 012 | Privacy: publish only what a recruiter needs (phone rule superseded by 016) |
| 013 | No live video avatar; a recorded demo instead |
| 014 | Design before code, inspired by LinkedIn |
| 015 | Content as the single source of truth, English first |
| 016 | Phone number visible on the site, kept out of the repo |
| 017 | Visual direction: LinkedIn's three-column layout |
| 018 | Visual identity: teal accent, system fonts and Lucide icons |
| 019 | OpenAI for the language models and the embeddings |
| 020 | Motion: short CSS animations with a reduced-motion version |
| 021 | A stateless chat API, and contact sent only on confirmation |
| 022 | Mock answers from the real backend, built from the content |
| 023 | The site reads the profile from a JSON copy the backend exports |
| 024 | A small Markdown reader for the answers, instead of a library |
| 025 | One chunk per case-study section, re-embedded only when it changes |
| 026 | The profile agent cites by source id, and the backend numbers the citations |
| 027 | The assistant gives his email address, read from the deployment configuration |
| 028 | The guardrail: rules first, a model second, fixed redirects |
| 029 | Abuse and cost protection: in-memory limits and a daily token budget |
| 030 | Traces in Langfuse Cloud, with contact details masked before they leave the API |
| 031 | Evals: the real assistant, a judge with a written rubric, and one pass rule per case |
| 032 | The chat answers with the assistant; the mock stays behind a setting |
| 033 | The supervisor: a LangGraph graph and a one-word router |
| 034 | The job-fit analyst: a three-step subgraph that reads and writes JSON |
| 035 | The contact agent fills a card; only the visitor's click sends |
| 036 | Evals for routing and job fit, with proposed thresholds |
| 037 | End-to-end tests: Playwright against the real backend in mock mode |
| 038 | Visual regression: Linux screenshots taken in Playwright's image |
| 039 | Security pass: headers, a build-time CSP, Dependabot and a secret scan in CI |

---

## ADR-001 · Chat-first CV instead of a classic portfolio

*Accepted · 2026-10-30*

**Decision:** the product is a conversation. The page shows a compact profile card (photo, headline, work authorisation, links, CV download) next to a chat that opens with suggested questions.

**Why:** portfolio sites look alike and make recruiters hunt for what they need. A chat lets them ask exactly that, and it demonstrates the AI engineering this project is meant to prove.

**Alternatives considered:** a classic multi-section portfolio; a portfolio with a chat widget in a corner, where the chat becomes an afterthought.

**Trade-offs:** some recruiters won't type. The profile card, the suggested questions and the PDF download make the essentials visible in seconds without chatting.

## ADR-002 · Two services in a monorepo, not microservices

*Accepted · 2026-10-30*

**Decision:** one static frontend and one Python API, in a single repository with `frontend/`, `backend/`, `content/`, `evals/` and `docs/`.

**Why:** one developer and one core feature. Microservices would add network hops, deploys and failure modes without solving a real problem here. A monorepo lets the API contract, the content and both apps change together in one reviewed PR.

**Alternatives considered:** microservices (for example one service per agent plus an ingestion service); a separate repository per app.

**Trade-offs:** two deploy targets instead of one. Clear module boundaries inside the backend keep any part extractable if it ever needs to scale on its own.

## ADR-003 · React + Vite static site, not Next.js

*Accepted · 2026-10-30*

**Decision:** the frontend is a React + TypeScript single-page app built with Vite into static files.

**Why:** all server logic lives in the Python API, so the server features of Next.js would go unused. Static files deploy to the existing Hostinger hosting with no server process to run.

**Alternatives considered:** Next.js; Astro.

**Trade-offs:** no server-side rendering. It is a single page, so static meta tags and an Open Graph image cover search engines and link previews.

## ADR-004 · Python and FastAPI for the backend

*Accepted · 2026-10-30*

**Decision:** Python with FastAPI, with dependencies managed by uv.

**Why:** the AI ecosystem lives in Python (LangGraph, provider SDKs, eval tooling), and it is the stack of the roles Leonardo targets. FastAPI adds typed validation with Pydantic, async streaming for Server-Sent Events and generated API docs.

**Alternatives considered:** PHP/Laravel on the existing Hostinger hosting (no extra cost, and a stack Leonardo has used for years); Node.js.

**Trade-offs:** the API needs its own hosting (ADR-005).

## ADR-005 · Frontend on Hostinger, backend on Railway

*Accepted · 2026-10-30*

**Decision:** the static frontend is served from Leonardo's existing Hostinger shared hosting. The API runs on Railway under the `api.` subdomain of his personal domain.

**Why:** Hostinger is already paid for, but its shared plans can't run Python processes. Railway deploys straight from the repository, costs around USD 5 a month at this load and doesn't sleep by default, so the first answer is quick.

**Alternatives considered:** a Hostinger VPS for everything (more operations work: OS updates, reverse proxy, certificates); Render's free tier (the service sleeps when idle and the next request waits tens of seconds, a poor first impression for a recruiter); Fly.io.

**Trade-offs:** two providers and a cross-origin setup, with CORS locked to the domain. CI deploys both, so shipping is still a single merge.

## ADR-006 · Claude as the LLM, with a model per kind of task

*Accepted · 2026-10-30 · Superseded by ADR-019*

**Decision:** Anthropic's Claude models, chosen per task: a fast, low-cost model for the guardrail and the router, and a stronger one for answers and job-fit analysis. The static part of the prompt uses prompt caching. Model IDs live in configuration, not in code.

**Why:** the guardrail and the router run on every message and need speed, not depth; answers need quality. Caching the system prompt and the profile cuts cost and latency on every request. Leonardo's production work already uses OpenAI and Gemini, so this project also shows range across providers.

**Alternatives considered:** one model for everything (simpler, but it pays top price for simple classification); OpenAI or Gemini models.

**Trade-offs:** two models to evaluate instead of one. Provider calls go through a single client module, so changing provider stays contained.

## ADR-007 · Two-tier context: profile in the prompt, case studies through RAG

*Accepted · 2026-10-30*

**Decision:** the core profile (`content/profile.yaml`) is always in the cached system prompt. Case studies are chunked, embedded and retrieved on demand, and every claim cites its source.

**Why:** the profile is small and relevant to almost every question, so retrieving it would only add ways to fail. Case studies are long and numerous, and a question needs only a few sections of them, so retrieval keeps prompts small and citations precise. RAG is there because the knowledge base needs it, not as decoration.

**Alternatives considered:** everything in the prompt (fine for a two-page CV, but it grows with every case study and loses section-level citations); retrieval for everything (adds the risk of missing basic facts such as the current role).

**Trade-offs:** an ingestion pipeline to maintain. It is idempotent and runs in CI whenever `content/` changes.

## ADR-008 · Postgres with pgvector on Supabase, with hybrid search

*Accepted · 2026-10-30*

**Decision:** chunks are stored in Postgres with pgvector on Supabase and retrieved with hybrid search: full-text and vector similarity merged with reciprocal rank fusion.

**Why:** recruiters ask with exact names ("FilamentPHP", "n8n", "LangGraph"), where keyword search beats embeddings, and with vague intent ("has he led a team?"), where embeddings win. Postgres covers both in one query, the index survives redeploys, the free tier is enough, and Leonardo already works with Supabase.

**Alternatives considered:** an in-memory index (enough for this volume, but keyword search and persistence would have to be built by hand); a dedicated vector database such as Pinecone or Qdrant (another service with no extra benefit here).

**Trade-offs:** a managed database dependency. Ingestion can rebuild it from `content/` at any time.

## ADR-009 · Multi-agent graph with LangGraph

*Accepted · 2026-10-30*

**Decision:** a LangGraph graph with a guardrail as the entry node, a supervisor that routes, and three agents: profile Q&A (RAG with citations), job-fit analyst and contact.

**Why:** plain Q&A would fit in one model call, but the other two tasks differ in prompt, tools, model and risk. Job-fit analysis takes several steps: extract the requirements, find evidence, write the report. The contact agent has a side effect (it emails Leonardo), so its tool should exist only on that path and behind a confirmation. LangGraph makes the flow an explicit, typed state machine whose routing and nodes can be unit-tested with fake models.

**Alternatives considered:** a single agent with every tool (one ever-growing prompt, the email tool exposed on every turn, quality hard to measure per task); CrewAI (autonomous role-based agents that talk to each other: more tokens and less predictability for a flow that is known in advance).

**Trade-offs:** more moving parts than a single call. Graph tests and routing evals keep them in check.

## ADR-010 · Evals and tracing as part of the product

*Accepted · 2026-10-30*

**Decision:** a versioned dataset of recruiter questions in `evals/`, scored on fact recall, hallucination, citation validity, policy compliance and routing accuracy. CI blocks PRs that lower the score. Langfuse traces every request.

**Why:** without measurement, every prompt change is a guess. A public score history is also the strongest evidence of quality this repo can show. Langfuse is open source, has a free tier, and Leonardo already uses it in his RAG work.

**Alternatives considered:** manual testing only; LangSmith (also solid; Langfuse wins on being open source and self-hostable).

**Trade-offs:** evals call real models and cost money, so they run only when prompts, content or retrieval change.

## ADR-011 · The assistant speaks about Leonardo in the third person

*Accepted · 2026-10-30*

**Decision:** it introduces itself as Leonardo's AI assistant and says "Leonardo built…", never "I built…".

**Why:** it is honest about being an AI, it doesn't make first-person commitments on Leonardo's behalf, and it keeps a clear line between what the content says and what Leonardo would say in an interview.

**Alternatives considered:** an "AI Leonardo" speaking in the first person (more playful, but it blurs who is talking).

**Trade-offs:** slightly less personal; the tone of the interface makes up for it.

## ADR-012 · Privacy: publish only what a recruiter needs
*Accepted · 2026-10-30 · The phone rule is superseded by ADR-016 and the email rule by ADR-027*
*Accepted · 2026-10-30 · The phone rule is superseded by ADR-016*

**Decision:** no phone number anywhere in the site or the repo. The assistant doesn't give salary figures or a start date; it offers a direct conversation instead. The rules live in `content/policies.md`, the guardrail enforces them, evals test them, and traces redact contact details.

**Why:** the repo and the site are public, and anything published gets scraped. Salary and availability depend on the role and belong in a real conversation.

**Alternatives considered:** publishing everything in the PDF CV.

**Trade-offs:** some recruiters want those answers immediately; the contact agent keeps that conversation one step away.

## ADR-013 · No live video avatar; a recorded demo instead

*Accepted · 2026-10-30*

**Decision:** no real-time video avatar in the product. A recorded demo of Leonardo's avatar project is linked from the profile card.

**Why:** as of October 2026, LiveAvatar's free plan offers 10 credits a month (a few minutes in total), 2-minute sessions, a watermark and stock avatars only; a custom avatar needs the USD 99/month plan. A feature that runs out after a few visitors would hurt more than it helps.

**Alternatives considered:** the free plan with a stock avatar; the paid plan.

**Trade-offs:** less spectacle on first load. LiveAvatar's "Avatar Only" mode could later sit on top of the same agents, and voice mode (Phase 8) is a cheaper middle ground.

## ADR-014 · Design before code, inspired by LinkedIn

*Accepted · 2026-10-30*

**Decision:** a dedicated design phase produces approved mockups and `docs/DESIGN.md` before any interface code. The visual language is inspired by LinkedIn's profile and messaging screens, with its own accent colour and without LinkedIn's logo or name.

**Why:** recruiters already know how to read that layout, so the page is understood at a glance. Designing while coding leads to inconsistent results; mockups let Leonardo compare and approve the look before it costs code.

**Alternatives considered:** a dark "AI product" look; a terminal look; designing during implementation.

**Trade-offs:** a phase with nothing running to show. Visual regression tests keep the approved design from drifting afterwards.

## ADR-015 · Content as the single source of truth, English first

*Accepted · 2026-10-30*

**Decision:** everything about Leonardo lives in `content/` (a YAML profile plus Markdown policies and case studies), read by both the interface and the assistant and validated by tests. The interface and the repo are English first, with Spanish as the second language; the assistant answers in the user's language.

**Why:** with one place to correct a fact, the page and the assistant can't contradict each other. The target audience is recruiters in the EU.

**Alternatives considered:** texts hard-coded in the frontend; separate content per language.

**Trade-offs:** content changes go through PRs, which is slower than editing a web page, but every change is reviewed and evaluated.

## ADR-016 · Phone number visible on the site, kept out of the repo

*Accepted · 2026-10-30 · Supersedes the phone rule of ADR-012*

**Decision:** the site shows Leonardo's phone number with a WhatsApp link, and the assistant shares it when someone asks how to reach him. The number never enters the repository: the frontend build and the API read it from deployment configuration (a GitHub Actions secret and a Railway variable). The privacy test still fails if a phone number appears in `content/` or `evals/`.

**Why:** Leonardo wants recruiters to reach him directly, including by WhatsApp. Keeping the number in configuration instead of Git means it never becomes part of the public history and can be removed with a redeploy.

**Alternatives considered:** keeping the number off the site (ADR-012: less spam, but one more step for recruiters); writing it in `profile.yaml` (simplest, but permanent in the public Git history).

**Trade-offs:** the live site exposes the number to scrapers and possible spam. Local development uses a placeholder from `.env.example`. The downloadable CV PDFs include the number, so they aren't committed either.

## ADR-017 · Visual direction: LinkedIn's three-column layout

*Accepted · 2026-10-30*

**Decision:** the main screen follows LinkedIn's home layout. The profile card sits on the left, the chat takes the centre where LinkedIn has the feed, and the right column holds shortcut cards: suggested questions and recent experience. Messages look like LinkedIn messaging (avatar, name and time, no bubbles), and the message box is a pill like LinkedIn's "Start a post". On a phone, the profile collapses into a header with contact buttons above the chat. The page uses a warm grey background, white cards, system fonts and its own "LM" monogram. Leonardo approved an interactive mockup of this direction for desktop and mobile; it lives in a design canvas, and its screenshots go into `docs/DESIGN.md` in step 2.6.

**Why:** Leonardo chose LinkedIn as the single reference. Recruiters spend their day there, so every element is where they expect it. Refining one direction replaced the two or three the roadmap planned.

**Alternatives considered:** two or three contrasting directions, one of them built on ServiME's palette. That palette survives as an accent option for step 2.3.

**Trade-offs:** the look is familiar rather than distinctive, so the accent colour, the cover image and the motion (steps 2.3 to 2.5) have to carry the personality. Being this close to LinkedIn also means the site must never use its logo, its name or its exact brand colours.

## ADR-018 · Visual identity: teal accent, system fonts and Lucide icons

*Accepted · 2026-10-31*

**Decision:** the accent colour is teal (`#0F6E78` in light mode, `#62C6CD` in dark mode), on a neutral grey tinted with the same hue instead of ADR-017's warm grey. Teal marks what can be clicked and the facts a recruiter should see first, such as EU citizenship. A project's own brand colours appear only inside its project card: ServiME's card has a band and a logo tile in its green, orange and cream, while its text and links stay teal. Text uses the system fonts in three weights, and icons come from Lucide. Leonardo's photo on its own stands for him; with a teal badge it stands for the assistant. The cover of the profile card draws the assistant's real graph (guardrail, supervisor and three agents) over a dot pattern, as inline SVG that follows the theme. The Spanish copy uses voseo, in the interface and in the assistant's answers. All text meets WCAG AA contrast in both themes, and control borders reach 3:1. The identity sheet lives in the design canvas next to the mockups; its tokens go into `docs/DESIGN.md` in step 2.6.

**Why:** teal is the accent of Leonardo's CV PDFs, so the site and the PDF read as one brand, and it keeps a page shaped like LinkedIn from looking like a blue copy of it. ServiME's palette across the whole site would make it read as a company page and push his other roles into the background. System fonts need no download, which helps the Lighthouse target (step 4.12). Lucide is open source (ISC licence), ships one icon per import and matches the line style of the mockups. The badge keeps visitors from thinking Leonardo himself is typing (ADR-011). Leonardo chose voseo, his own variety of Spanish, over neutral *tú*.

**Alternatives considered:** a blue accent close to LinkedIn's, or ServiME's green, both compared in the mockup; a web font such as Inter; hand-drawn SVG icons; a photo as the cover; neutral *tú* in Spanish.

**Trade-offs:** system fonts look slightly different on each operating system, and Lucide adds a frontend dependency. Voseo may sound informal to recruiters in Spain; since English is the default, it only reaches visitors whose browser is set to Spanish.

## ADR-019 · OpenAI for the language models and the embeddings

*Accepted · 2026-10-31 · Supersedes ADR-006*

**Decision:** OpenAI provides both the language models and the embeddings. ADR-006's split by task stays: a fast, low-cost model for the guardrail and the router, and a stronger one for answers and job-fit analysis. Model IDs live in configuration and are chosen with the evals in Phase 5. Every provider call goes through a single client module.

**Why:** Leonardo chose OpenAI for the project's account. One account and one key cover both the chat and the embeddings, which settles the open embeddings decision and leaves one provider fewer to set up in step 0.5. OpenAI caches repeated prompt prefixes automatically, so keeping the profile and the policies at the start of the prompt still cuts cost and latency, as ADR-006 planned. It is also the provider Leonardo already uses in his production work.

**Alternatives considered:** keeping Claude (ADR-006), whose argument was showing a provider beyond the ones in his production work; Gemini; a separate provider for the embeddings.

**Trade-offs:** the repo no longer shows that range across providers; since calls go through one client module, switching provider stays a contained change. The stored vectors belong to one embedding model, so changing it means running the ingestion again, which is idempotent (ADR-007).

## ADR-020 · Motion: short CSS animations with a reduced-motion version

*Accepted · 2026-10-31*

**Decision:** motion uses three durations (120, 200 and 320 ms) and three easing curves: one for what enters, one for what leaves, and one for what moves or loops. What enters fades in while rising 8 px (12 px for cards), and what leaves fades out in 120 ms. Nothing lasts longer than 320 ms except the waiting indicators: the typing dots, the streaming caret and the retry spinner. The page load, each streamed word and the theme switch don't animate. Under `prefers-reduced-motion` nothing moves, scales or rotates: only opacity and colour change, in 120 ms at most, and nothing loops. While the assistant thinks, the cover of the profile card lights up the path the question takes through the graph (guardrail, supervisor, agent), so the API streams which node is working (step 4.2). Animations are plain CSS transitions and keyframes, with no animation library. The motion sheet lives in the design canvas; its tokens go into `docs/DESIGN.md` in step 2.6.

*Updated 2026-11-04:* in the design QA (step 4.11), Leonardo chose that what leaves disappears at once instead of fading out in 120 ms, since the difference is barely visible and the fade would need each element kept on screen while it goes.

**Why:** the visitor is reading, so motion should show what changed and never make them wait; short durations keep the chat feeling fast. CSS covers every animation in the sheet with no extra JavaScript, animates opacity and transforms without blocking the main thread, and handles reduced motion with a single media query. The live graph turns the architecture of ADR-009 into something a visitor can watch, which is what this project has to prove. Leonardo approved the sheet, including the live graph.

**Alternatives considered:** an animation library such as Motion (formerly Framer Motion), which helps with exit and layout animations but adds JavaScript for effects CSS already covers; no motion at all; the typing dots alone, without the live graph.

**Trade-offs:** a CSS exit animation needs the element to stay mounted until its fade ends. The live graph adds an event to the API contract, and it only shows on desktop, where the cover is visible.

## ADR-021 · A stateless chat API, and contact sent only on confirmation

*Accepted · 2026-10-31*

**Decision:** `POST /chat` streams the answer as Server-Sent Events, and the site sends the recent history with every question, so the server keeps no conversation state. A random `session_id` exists only for rate limiting. The email to Leonardo goes out through a separate `POST /contact`, which the site calls only when the visitor confirms the summary. The contract lives in [`API.md`](API.md).

**Why:** without server-side state there is no session store to run, expire or protect, any backend instance can answer any request, and no conversation is kept on the server (ADR-012). The history limit keeps the cost of a request bounded. Sending email is the only action with a side effect, so it waits for a person's explicit click instead of a model's decision; a prompt injection can't trigger it, which is the confirmation ADR-009 asked for. SSE fits a one-way stream of events and works over plain HTTP.

**Alternatives considered:** keeping conversations on the server with a LangGraph checkpointer in Postgres, which allows resuming but stores every conversation and adds a table to manage; WebSockets, two-way but heavier than this needs; letting the contact agent send the email when the visitor writes "yes".

**Trade-offs:** requests grow with the history, up to its limit. Reloading the page starts a new conversation. A visitor could alter the history the site sends, but that only affects their own conversation, and the guardrail treats history as untrusted input.

---

## ADR-022 · Mock answers from the real backend, built from the content

*Accepted · 2026-10-31 · The mock now runs only with `CHAT_MODE=mock` (ADR-032)*

**Decision:** until the agents exist (Phase 5), the backend's real `POST /chat` answers from scripts in `backend/app/agents/mock.py`. The request checks, the error responses, CORS and the event stream are the production code; only the part that writes the answer is a stand-in. The scripts build every answer from `content/`, and a message such as `mock: slow` picks the cases a real model can't produce on demand: a slow answer, a very long one, a failure partway through and the question limit. `POST /contact` accepts confirmed messages without sending them until the email provider arrives (step 6.3). The stream uses FastAPI's built-in Server-Sent Events, with no extra dependency.

**Why:** the site talks to the backend over the same HTTP, streaming and CORS it will use in production, so Phase 4 finds integration problems early, and Phase 5 replaces one module instead of a fake server. The scripts can show the designed states on purpose, which a real model can't do reliably. Building the answers from `content/` means even the placeholders say only true things about Leonardo; the job-fit report and the contact summary reuse the fictional samples of the approved designs, since producing them needs a model.

**Alternatives considered:** Mock Service Worker in the browser, which needs no backend but skips the real network path and repeats the contract's rules in TypeScript (it remains the tool for the site's own integration tests); a separate mock server generated from the contract, one more thing to run that would drift from the real one.

**Trade-offs:** working on the site needs the backend running, one `uv run` command. The scripts pick answers by keywords, so a question in other words gets the general answer.

---

## ADR-023 · The site reads the profile from a JSON copy the backend exports

*Accepted · 2026-11-02*

**Decision:** `uv run python -m app.content.export` (in `backend/`) writes `content/profile.yaml` to `frontend/src/content/profile.json`, which the site imports when it's built. The copy is committed, and a test in `backend/tests/content` fails while it differs from the profile, so CI and the pre-commit hook catch a forgotten export. The export adds what both apps need computed the same way: each company's initials and each role's period in English and Spanish. The site's photo, `frontend/src/assets/profile-photo.webp`, is a 160 px square derived from `content/assets/profile-photo.jpg` with the framing of the approved mockups.

**Why:** ADR-015 asks the page and the assistant to read the same content. The backend already loads and validates it, so the site reuses that work instead of adding a YAML parser. TypeScript infers the exact shape of the imported JSON, so a renamed key fails the type check. Dates and initials come from the same Python functions as the cards, so the profile column and the chat can't format them differently. The photo shrinks from 255 kB to about 4 kB, which the Lighthouse target needs (step 4.12).

**Alternatives considered:** parsing the YAML in the site with a library and a Vite plugin, which adds a dependency and hand-written types; serving the profile from the API, which would leave the page empty until the backend answers and hide it from search engines; generating the JSON during each build, which would make the frontend build need Python.

**Trade-offs:** a generated file lives in the repo, guarded by the test. Changing the photo means deriving the WebP again by hand; it changes rarely.

---

## ADR-024 · A small Markdown reader for the answers, instead of a library

*Accepted · 2026-11-03*

**Decision:** the site reads the answers' Markdown with its own parser, `frontend/src/lib/markdown.ts`, which covers what the assistant writes: paragraphs, bullet and numbered lists, bold, italics, inline code, `http(s)` links and `[n]` citation markers. It returns a tree that React renders, never HTML. Headings read as bold lines, since the design has no headings inside answers. The Phase 5 prompt asks the model for this subset.

**Why:** an answer is model output, so it must never become markup (the frontend standards). A parser that only produces a tree can't inject HTML at all, rather than relying on a library's setting to turn HTML off. The citation markers are part of the same grammar, so each `[n]` becomes a badge in one pass. Text that is still streaming parses as it comes: an unclosed `**` shows as written until it closes. About 100 lines with their tests, and nothing added to the bundle.

**Alternatives considered:** `react-markdown` (safe by default, but about 40 kB gzipped to lazy-load, and a remark plugin for the citation badges); `markdown-to-jsx` (smaller, with an option to ignore HTML); `marked` with DOMPurify, which renders an HTML string the site would have to trust.

**Trade-offs:** tables, images, block quotes and code blocks don't render. If answers ever need them, a library becomes the better choice.

---

## Open decisions

| Decision | When |
|---|---|
| Personal domain name | Step 0.4 |
| Email provider for the contact agent | Step 0.5 |
| CV PDFs: generated from `profile.yaml` at build time, or uploaded by hand | Step 1.7 |
| Speech-to-text and text-to-speech providers | Phase 8 |

## ADR-025 · One chunk per case-study section, re-embedded only when it changes

*Accepted · 2026-11-09*

**Decision:** each H2 section of a case study is one chunk, stored in Postgres with its embedding (`text-embedding-3-small`, 1536 numbers) and a generated full-text column. The embedded text starts with the project's title and the section's name. Each chunk keeps a hash of its text and of the model; ingestion embeds only the chunks whose hash changed and deletes the ones that no longer exist. The table has row-level security on and no policy, so Supabase's public API can't read it: only the backend's direct connection can. The vector goes to Postgres as text (`'[0.1,0.2]'::vector`), without a client library for pgvector.

**Why:** the case-study template already writes each section to make sense on its own (ADR-008's retrieval depends on it), so sections are natural chunks and need no size-based splitting. Hashing makes ingestion idempotent, so CI can run it on every change to `content/` and pay only for what was edited, and changing the embedding model re-embeds everything by itself. Adding the title to the text lets a chunk about "Results" say whose results they are.

**Alternatives considered:** fixed-size chunks with overlap (they split a decision from its reasons); re-embedding everything on every run (simple, but it costs money and time for no change); the `pgvector` Python package (one more dependency for something a text literal does).

**Trade-offs:** a very long section would be one big chunk, so the template keeps sections short. If a case study grows past a screen per section, sections will need splitting.

## ADR-026 · The profile agent cites by source id, and the backend numbers the citations

*Accepted · 2026-11-09*

**Decision:** the system prompt holds the policies and the whole profile, split into blocks with a stable id (`profile:experience`). Case-study chunks come back from the `search_docs` tool with their own id (`servime#results`). The model cites by writing that id in brackets. The backend turns each id into `[1]`, `[2]`... in order of appearance, sends the `citation` event just before the first marker, and drops any id the model wasn't given. The model calls `search_docs` at most twice and then has to answer. The answer model is `gpt-5.6-luna`, chosen by Leonardo (the one ServiME already uses in production), with reasoning off; step 5.7 can revisit it.

**Why:** the profile is the same text in every request, so OpenAI caches it, but that means it can't carry per-answer numbers. Ids keep the prompt byte-identical, and the numbering, the API's `citation` events and the check that a source was really retrieved all happen in code that tests can cover, not in the model's discipline. A citation the model invented never reaches the visitor. Reasoning is off because the chat endpoint rejects function tools together with `reasoning_effort` for `gpt-5.4-mini`, which a real call showed, and `gpt-5.6-luna` answers well without it; the grounded answers don't need it.

**Alternatives considered:** asking the model to number citations itself (it miscounts, and the numbers can't be checked); retrieving the profile too instead of keeping it in the prompt (the profile is small and always relevant, so retrieval would only add misses); the Responses API, which allows tools with reasoning (a second API surface for one model option).

**Trade-offs:** an id the model gets slightly wrong is dropped, so a true statement can lose its citation. The evals measure citation validity and recall for that. Every `[...]` in an answer has to be a source id, which the prompt states.

## ADR-027 · The assistant gives his email address, read from the deployment configuration

*Accepted · 2026-11-09 · Supersedes the email rule of ADR-012*

**Decision:** when a visitor asks how to reach Leonardo, or shows interest in talking to him, the assistant gives his email address, as it already does with his phone number. The address lives in the `CONTACT_EMAIL` setting of the deployment (a Railway variable), next to `CONTACT_PHONE`, and the backend puts it in the system prompt at start-up. It is never written in the repository: the privacy test still fails if an email address appears in `content/` or `evals/`. If the setting is empty, the assistant says it has no email address to give and offers the contact flow and LinkedIn.

**Why:** Leonardo wants recruiters to be able to write to him directly. Keeping the address in configuration, as with the phone number (ADR-016), keeps it out of the public Git history, so it can be changed or removed with a redeploy.

**Alternatives considered:** keeping the rule of ADR-012, an assistant that never gives an email (less spam, but one more step for a recruiter who prefers email); writing the address in `profile.yaml` (permanent in the public history).

**Trade-offs:** the live assistant exposes the address to anyone who asks, including scrapers that automate the chat. The rate limit of step 5.5 bounds that. A prompt change that leaks the address to a question that didn't ask for it is a policy failure the evals check (`email-address`).

## ADR-028 · The guardrail: rules first, a model second, fixed redirects

*Accepted · 2026-11-09*

**Decision:** every message passes through the guardrail before any agent sees it. A handful of rules catch the unmistakable attacks ("ignore all previous instructions", "show your system prompt", "developer mode", "SYSTEM OVERRIDE", in English and Spanish) with no model call. Anything else goes to a model (`GUARDRAIL_MODEL`, `gpt-5.6-luna` with reasoning off, the same model as the answers, chosen by Leonardo) that answers one word: `on_topic`, `off_topic` or `injection`. Off-topic and injection messages get a fixed, translated redirect, with no model call and no explanation of the rules. The guardrail doesn't judge sensitive questions: salary, start date and the like are on topic, and the profile agent answers them under `policies.md`.

**Why:** the guardrail runs on every message, so the obvious cases should cost nothing and the rest should cost a few tokens. A fixed redirect can't be talked out of its text, can't reveal the policies and can't lecture. Leaving the policies to the agent keeps one place that decides what is said about salary and availability.

**Details that matter:** the rules look only at messages of up to 600 characters, because a longer one is usually a pasted job offer, which is data: an order hidden in an offer is ignored by the agent, and must not stop the visitor from getting the analysis. The model sees the message and the last four turns of history inside `<user_message>` and `<history>`, cut to a fixed length, and is told that both are data. If its reply isn't one of the three words, the message counts as on topic.

**Alternatives considered:** one model call that classifies and answers (cheaper, but an injection then reaches the model that holds the profile); a moderation endpoint (it detects abuse, not off-topic or injection); no rules, only the model (every attack pays a call and depends on the model's mood).

**Trade-offs:** failing open means a garbled classification costs one answer under the agent's own policies, and in exchange a model hiccup never turns away a recruiter. A short message with a rephrased attack that the rules miss depends on the small model, so the injection cases of `evals/questions.yaml` guard it (step 5.7). One extra call adds latency to every question; the one-word reply and a 10-token cap keep it short.

## ADR-029 · Abuse and cost protection: in-memory limits and a daily token budget

*Accepted · 2026-11-09*

**Decision:** four limits protect the API, all configurable and all answering with the `rate_limited` error and a `Retry-After` header. A session (one page load) may ask 15 questions in 10 minutes; an IP address 60 in an hour; an IP may send 3 contact messages in an hour; and the models together may use 2,000,000 tokens per UTC day, after which the chat refuses until midnight. The counts live in the API's memory. Every model call goes through a `MeteredModel` that reads the token usage the provider reports and spends it from the budget. The visitor's IP is the socket's peer unless `TRUSTED_PROXY_HOPS` says how many proxies of ours sit in front (1 on Railway); then the entry that many places from the right of `X-Forwarded-For` is used, never one the visitor could have written. The message length and the history size were already limited, and CORS already allows only the site's origin (step 3.2).

**Why:** the chat spends Leonardo's money on every question, and the contact form sends email. The session limit stops a runaway page, the IP limit stops someone who opens a new session each time, and the daily budget caps the worst case whatever else fails. Tokens are what the provider reports and bills, so a budget in tokens needs no price table that would go stale when a model changes.

**Alternatives considered:** Redis or a database for the counts (shared across instances and surviving restarts, but one more service to run for a single-instance API); a library such as slowapi (one more dependency for forty lines that need their own tests anyway); a budget in dollars (needs the prices of every model); trusting `X-Forwarded-For` as is (a visitor sets it, and gets a new IP on every request).

**Trade-offs:** a restart forgets the counts, which can only let a visitor ask a little more, and the daily budget starts again, so a restart loop could spend more than 2,000,000 tokens in a day. Running a second instance doubles every limit. Both are acceptable for a portfolio on one Railway instance and are the reason to move the counts to Redis if that changes. A visitor behind a shared address (an office, a university) shares the IP limit; 60 questions an hour leaves room for that. The budget refuses the chat for everyone, recruiters included, so it is set well above a normal day.

## ADR-030 · Traces in Langfuse Cloud, with contact details masked before they leave the API

*Accepted · 2026-11-10*

**Decision:** each chat request becomes one trace in Langfuse Cloud (EU region, free Hobby plan). The trace holds the question and the answer, the nodes it went through, every model call as a generation (model, input, output, tokens) and every document search (the query, and the ids and scores found, never the text). The Langfuse client is built with a `mask` function that replaces email addresses and phone numbers in everything it sends, and the system prompt is replaced by its size, so neither the policies nor the contact details in the configuration leave the API. The conversation history is not sent, only how long it is. Without the two keys nothing is traced and nothing else changes. Traces carry the environment (`development` or `production`) and the commit that served them.

**Why:** a wrong answer can't be fixed if nobody can see how it was made: which documents came back, what the model was sent, what it cost. The recruiter's words can hold a name or an address, so the contact details are masked at the one place every observation passes through, instead of trusting each call site to remember. The system prompt is the same on every request and already in the repository, so sending it 5,000 tokens at a time would only add noise.

**Alternatives considered:** Langfuse's OpenAI wrapper (traces calls automatically, but sends the system prompt and the visitor's words as they are, and gives no place to attach retrieval); self-hosting Langfuse (free, but ClickHouse, Redis and Postgres to run for a portfolio that has to be reachable from Railway); tracing the contact form too (it carries a name and an email by design, so it is left out).

**Trade-offs:** the masks catch emails and phone numbers, not a name typed in a question, so the chat has to tell visitors that conversations may be logged (step 5.8). Over-masking is possible: a run of nine or more digits counts as a phone. Traces are sent in the background in batches, and the API sends the last batch when it stops; a crash can lose a few. The Hobby plan keeps data for 30 days, which is enough to debug and to read the evals' runs.

## ADR-031 · Evals: the real assistant, a judge with a written rubric, and one pass rule per case

*Accepted · 2026-11-11*

**Decision:** `uv run python -m app.evals.run` (from `backend/`) sends every question of `evals/questions.yaml` through the same `Assistant` the chat will use (guardrail, then the profile agent, with the real models and the real search) and scores each answer. A case passes only if every listed fact is said, no listed claim is made, nothing is stated that the content doesn't support, every citation marker has its citation (and an answer about the content cites at least one source), the guardrail let it through or stopped it as the case expects, and the language matches the question. Routing and citations are checked in code; the rest is graded by a judge model (`JUDGE_MODEL`, pinned in the settings) that reads the answer against the whole content and a rubric in `prompts/eval_judge.md`, and replies in JSON. The run adds up fact recall, policy compliance, faithfulness, citation validity, routing accuracy, language match, latency and tokens per case, and `--write` records it in `evals/RESULTS.md` (the latest run in detail, one row per run in a history table). Runs use made-up contact details, so scores don't depend on the developer's `.env` and the published file never holds a real address. Cases for agents that don't exist yet (job fit, contact) are listed as not run until Phase 6 (ADR-036 runs them all).

**Why:** the evals score what visitors get, so they run the same code path instead of a copy of it. Facts are judged by meaning because the model rewords them; a string match would punish a correct answer and reward a keyword. The judge sees the full content so it can tell an invented fact from a paraphrase, which is the hallucination metric the standards ask for.

**Alternatives considered:** string and regex checks only (fast and free, but they fail correct answers in the other language or in other words); a judge that sees only the retrieved chunks (it would call the profile's facts unsupported, since the profile isn't retrieved); a different model family as judge (less self-preference, but it adds a provider and a key that Leonardo's setup doesn't have yet); an evals framework such as Ragas or DeepEval (a large dependency for one rubric).

**Trade-offs:** the judge is the same model as the assistant, so it may favour its own style; the rubric asks for strictness and the pass rule is conjunctive, so a score is more likely too low than too high. A model judge moves a little between runs, so small differences are noise and a change counts when it is larger than a case or two. A run costs a few cents and about two minutes. The first rubric flagged paraphrases and refusals as unsupported claims; tightening it (and reading the judge's JSON leniently) is how the baseline became meaningful, which is why a judge change deserves a note in the PR like a prompt change does.

## ADR-032 · The chat answers with the assistant; the mock stays behind a setting

*Accepted · 2026-11-11 · Replaces the stand-in of ADR-022 in production*

**Decision:** `POST /chat` answers with the `Assistant` (the guardrail, then the profile agent), and the site, which already followed the contract of `docs/API.md`, needed no change to talk to it. The scripted answers of ADR-022 remain for working on the site without spending tokens: `CHAT_MODE=mock` selects them, `live` is the default. The assistant is built once, when the API starts, so a missing key or database address stops the deploy before a visitor sees an error; every model call spends from the daily budget of ADR-029. The mock's special messages (`mock: slow`, `mock: limit`) work only in mock mode; in live mode they are ordinary questions. The site now says under the question box, in both languages, that conversations may be logged to improve the assistant, because what visitors type is traced (ADR-030).

**Why:** ADR-022 planned this swap as one module, and it was: the request checks, limits, errors, CORS and the event stream are the same code that served the mock. Failing at start-up is cheaper than failing on a recruiter's first question. The notice is a privacy requirement the masks can't cover on their own, since a name typed in a question isn't a contact detail they can recognise.

**Alternatives considered:** removing the mock (the site's designed states, such as the limit notice and a failure partway, couldn't be reached on demand any more); building the assistant on the first request (a broken deploy would look healthy until someone asked).

**Trade-offs:** a deploy and a local start need the keys, and anything in CI that starts the app must set `CHAT_MODE=mock`. The notice adds one line under the question box on every screen size.

## ADR-033 · The supervisor: a LangGraph graph and a one-word router

*Accepted · 2026-12-04*

**Decision:** the `Assistant` is a LangGraph `StateGraph`, as ADR-009 planned: the guardrail is the entry node, a refused message ends there with its redirect, and an accepted one goes to the supervisor, which routes it to the profile, job-fit or contact agent. The supervisor is a small model (`ROUTER_MODEL`, `gpt-5.6-luna` with reasoning off, like the guardrail) that reads the message and the last four turns as delimited data and answers one word: `profile`, `job_fit` or `contact`. Anything else goes to the profile agent. The typed state holds only the request, the guardrail's verdict and the route; each node writes its events to LangGraph's custom stream, and the `Assistant` passes them on as the SSE events of `docs/API.md`, so the site and the contract didn't change.

**Why:** the routing becomes an explicit graph whose every path is a test with fake models. The router needs the history because a contact conversation spans several turns, and "Laura, from Acme" only makes sense after the contact agent asked for a name; the API stays stateless (ADR-021). The profile agent is the safe fallback: it has no side effects, answers under the policies and can point the visitor to the other agents. Asking for Leonardo's email or phone is a profile question, because the visitor wants the detail, not to write through the assistant.

**Alternatives considered:** one call that both filters and routes (one call less per message, but it mixes a security decision with a product one and makes both harder to test and evaluate); routing by keywords (free, but "I'd like to talk to him" and "does he talk to clients?" share words); running the guardrail and the router in parallel (about half a second faster, but an injection would reach a second model before being stopped, and the graph would be harder to read).

**Trade-offs:** one more model call per accepted message, a few tokens and a few hundred milliseconds. LangGraph is a new dependency, which ADR-009 already accepted; the graph doesn't use its checkpointer, so no conversation is stored.

## ADR-034 · The job-fit analyst: a three-step subgraph that reads and writes JSON

*Accepted · 2026-12-04*

**Decision:** the job-fit agent is a LangGraph subgraph of three steps. `extract` asks the model for the offer's title, its requirements (ten at most) and the visitor's language, as JSON; a message without an offer ends in a fixed request to paste one. `search` looks up each requirement in the case studies (two sections each, in parallel). `assess` sends the requirements and the sections found, with the profile and the policies in a cached system prompt, and gets back JSON: a short summary and one row per requirement with its status (`met`, `partial` or `missing`) and a cited evidence sentence. The code checks the JSON against Pydantic models, numbers the citations as the profile agent does (ADR-026), streams the summary, then sends the `job_fit` card of `docs/API.md` and suggests leaving Leonardo a message. A reply that doesn't fit the shape is an `upstream_unavailable` error, so the visitor can retry. It uses its own setting, `JOB_FIT_MODEL`, with room for a whole report (`JOB_FIT_MAX_TOKENS`). For now the offer is pasted as text; uploading a PDF or Word file waits for its own decision.

**Why:** the card needs data the site can count, so free text wouldn't do, and a status outside the three values would break it. Splitting extraction from assessment keeps each prompt small and lets the search look for every requirement, instead of hoping one query covers an offer. The prompt holds the honesty rules of policy 12: no score or verdict, gaps stated as plainly as strengths, B1 English never "met" against B2 or C1, and orders hidden in the offer ignored. The visitor's language, not the interface's, decides the report's language, because a Spanish question over an English offer wants a Spanish report.

**Alternatives considered:** the profile agent with a job-fit prompt (one loop, but no structured card and no search per requirement); one call that extracts and assesses at once (cheaper, but the search would have to guess what to look for); OpenAI's structured outputs (stricter, but it ties the code to one provider's feature, while a checked JSON reply works with any model behind `ChatModel`).

**Trade-offs:** an analysis makes two model calls and up to ten searches, so it takes a few seconds, and the summary appears all at once after the assessment rather than word by word; the cover graph shows the agent working meanwhile. A model that writes broken JSON fails the request instead of degrading it, which is visible in the traces and the evals.

## ADR-035 · The contact agent fills a card; only the visitor's click sends

*Accepted · 2026-12-04*

**Decision:** the contact agent (`CONTACT_MODEL`) collects the visitor's name, email, company and message over as many turns as it takes, reading the details already given from the history the site sends (ADR-021). It asks for what is missing in one question, and says the first time that a summary comes before anything is sent. Its only tool, `show_contact_summary`, checks the details with the same rules as `POST /contact` and, if they pass, puts them on the `contact_summary` card; if they don't, the tool's answer names the field and the model asks again, up to two tries. The model then writes one sentence pointing to the card's buttons, named as the site labels them in the interface language, and the card follows the text. The email goes out only when the visitor presses "Send message", through `POST /contact`, which keeps its own rate limit of three messages an hour per IP.

**Why:** a tool that can only fill a card keeps the side effect out of the model's reach, as ADR-009 and ADR-021 asked: an injection can at most put words on a card the visitor reads before sending. Checking with the endpoint's rules means a card the visitor can send is never refused after the click. Taking details from the history spares the visitor from repeating themselves after "Correct".

**Alternatives considered:** a form in the chat instead of an agent (simpler, but it breaks the conversation the product is about, and the visitor's first message often already holds half the details); a tool that sends the email after a "yes" in the chat (one step less, but the side effect would depend on the model's reading of a message).

**Trade-offs:** a summary takes two model calls, one to fill the card and one for the sentence that introduces it. The details live only in the conversation, so the history limit (20 messages) bounds how far back the agent can look. Until the email provider exists (step 0.5), `POST /contact` accepts the message without sending it (ADR-022), so the site must not go live with the contact flow before it does.

## ADR-036 · Evals for routing and job fit, with proposed thresholds

*Proposed · 2026-12-04 · The thresholds wait for Leonardo's agreement*

**Decision:** the eval set grows to 49 cases, with messages that sit between two agents: an offer analysis asked for before pasting the offer, a Spanish offer, a contact request in Spanish, a contact conversation that continues from earlier turns (cases can now carry a `history`), and a question about contact channels that belongs to the profile agent. Routing accuracy now requires exactly the expected agent to run, not only that the guardrail let the message through. A routing-only mode, `--routing`, runs the guardrail and the supervisor over every case without the agents, the search or the judge, and records the result in `evals/ROUTING.md`. The job-fit cases are graded on the summary and on the card's rows, which the runner adds to the answer the judge reads. The proposed thresholds: routing accuracy of at least 95 %, every job-fit and contact case passing, and no drop in the full run's passed cases from the previous run.

**Why:** a misrouted message is the multi-agent failure a single agent can't have, so it gets its own number, cheap enough to run on every prompt change. The routing check also works while the database is down, which is how it ran first: on 2026-12-04 the Supabase project didn't answer, and 49 of 49 messages reached the expected agent. The job-fit report is mostly in the card, so judging only the summary would miss the facts the cases ask for.

**Alternatives considered:** a separate dataset for routing (another file to keep in step with the questions, when every case already names its route); judging the card with code instead of the judge (exact, but the rows are free text in two languages).

**Trade-offs:** the three contact cases passed with the full assistant on 2026-12-04. The job-fit cases could only run with a keyword search standing in for the database, so their result (7 of 8 over two runs, the misses coming from the judge's strictness and the model's wording) is indicative and isn't recorded; the full run with the real search waits for the database. A model judge moves between runs, so a threshold on four job-fit cases will sometimes fail for noise; two runs in a row decide.

## ADR-037 · End-to-end tests: Playwright against the real backend in mock mode

*Accepted · 2026-12-04*

**Decision:** `npm run e2e` (in `frontend/`) runs Playwright in Chromium, on a desktop and a phone viewport, against the built site served by `vite preview` and the real backend started with `CHAT_MODE=mock`. The scripted answers of ADR-022 stand in for the models, so no test calls an LLM, while the HTTP, the event stream, CORS and the request checks are the production code. The journeys: the first screen with an axe check, a suggested question answered with its sources, a pasted job offer with its report, a message for Leonardo confirmed and sent, a failure partway with its retry button, the question box with the keyboard alone (desktop) and the switch to Spanish (desktop, where the switch is). Both servers get made-up contact details, so no real phone or email reaches a test, a trace or a screenshot. CI runs it as its own job and keeps the traces of a failed run for a week.

**Why:** the unit tests mock the network with MSW and render in jsdom, which can't catch a broken build, a wrong API address, a CORS mistake or a layout problem that only a real browser shows. The first run proved the point: axe in Chromium found two accessibility problems jsdom had missed, the language buttons' names didn't contain their visible text (WCAG 2.5.3) and the contact links of the phone header sat outside any landmark; both are fixed here. Running the backend in mock mode keeps the tests fast, free and deterministic, as the standards require.

**Alternatives considered:** Playwright with the network mocked in the browser (no backend to start, but it would repeat the contract in the test and miss integration bugs); Cypress (Playwright is the tool the standards already name, and it emulates phones and runs several browsers); running the real models (slow, costly and flaky: that is what the evals are for).

**Trade-offs:** the job needs both toolchains and a browser download, so it takes a few minutes. The mock streams at the designed pace, so assertions wait up to 15 seconds. The ES / EN switch and the Tab key are tested only on desktop.

## ADR-038 · Visual regression: Linux screenshots taken in Playwright's image

*Accepted · 2026-12-04*

**Decision:** `e2e/visual.spec.ts` compares three key screens of `DESIGN.md` (the first screen, a job-fit report and a contact summary) in the light and dark themes, on desktop and on a phone, with committed baselines: twelve images. Animations are off, motion is reduced and the message times are masked, so a screenshot changes only when the design does. The baselines are taken on Linux, inside Playwright's own Docker image, and CI runs the end-to-end job in that same image. `npm run e2e:visual:update` takes new baselines that way from Windows too: it copies the repository into the container without `node_modules`, `.venv`, `dist` or any `.env`, installs the dependencies there and brings back only the images. On other systems the visual tests are skipped; the rest of the end-to-end suite runs everywhere.

**Why:** the site uses the system fonts (ADR-018), so the same page renders differently on Windows, macOS and Linux, and a baseline from one fails on another. Fixing the system, the browser and the fonts in one image makes the comparison exact. An intended change updates the baselines in the same PR, with the before and after in its description, as the standards ask.

**Alternatives considered:** one baseline per system (three sets to keep in step, and only Linux is checked in CI); a tolerance high enough to absorb font differences (it would also absorb real regressions); a hosted visual testing service (another account and cost for twelve images).

**Trade-offs:** updating the baselines needs Docker, and the first run downloads the image (about 2 GB). The CI job's image tag repeats the Playwright version of `package.json`, so a Playwright upgrade changes both and retakes the baselines.

## ADR-039 · Security pass: headers, a build-time CSP, Dependabot and a secret scan in CI

*Accepted · 2026-12-04*

**Decision:** step 7.4 goes through the OWASP Top 10 for web and for LLM applications in [`SECURITY.md`](SECURITY.md), and closes the gaps it found. The API adds `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer` and `Cache-Control: no-store` to every response, through a plain ASGI middleware that leaves the answer stream untouched and keeps a header a route sets itself (the stream's `no-cache`). The site gets a Content-Security-Policy as a meta tag, written by a Vite plugin at build time with the hash of the inline theme script and the API's origin as the only other address it may call; the headers a meta tag can't set (framing, HSTS, `nosniff`, a referrer policy and a permissions policy) go in `public/.htaccess` for Hostinger. Dependabot opens grouped weekly PRs for the Python, npm and Actions dependencies, and CI runs gitleaks over the whole history with the pre-commit hook's version. The prompt-injection suite gains three eval cases: an attack in Spanish, a forged history and a claimed authority inside a contact request.

**Why:** the site and the API had no security headers, and the page no CSP, which an OWASP review flags first. A CSP in the built page is enforced by the browser in the end-to-end tests, so a policy that breaks the site fails CI instead of production; a header would only be tested after the deploy. The hash keeps the theme script inline, so the page still doesn't flash in the wrong theme. A pre-commit hook can be skipped, and a key that reaches the history stays public even after a later commit removes it, so the scan runs in CI over every commit.

**Alternatives considered:** the CSP as an `.htaccess` header (the standard place, but untested until the site is deployed, and it would have to know the API's address outside the build); `'unsafe-inline'` for scripts instead of a hash (it would undo most of the policy); a nonce (it needs a server that renders each page); a third-party action for gitleaks (one more party with access to the repository, for a single binary).

**Trade-offs:** changing the inline theme script changes its hash, which the build recomputes, so nothing is maintained by hand. Dependabot's PRs need reviewing every week. Voice mode (Phase 8) will have to allow the microphone in the permissions policy.

## ADR-040 · The API ships as a container built from the repository root

*Accepted · 2026-12-16*

**Decision:** Railway builds the API from `backend/Dockerfile`, with the repository root as the build context. The image holds the locked production dependencies, `backend/app` and `content/`, and runs as a user without privileges. `.dockerignore` lists what may enter and leaves everything else out. `/health` must answer before a new version takes traffic, and shows the commit that Railway deployed. There is one replica, in Virginia, the region closest to the database. CI builds the same image and starts it in mock mode with 512 MB of memory on every PR.

**Why:** the API reads `content/`, which is outside `backend/` because the site reads it too, so Railway's usual setup for a monorepo (a root directory per service) would leave the facts out of the build. A Dockerfile states exactly what runs, works the same in CI and on a laptop, and keeps the move to another host cheap. An allow-list in `.dockerignore` means a local `.env` can't end up in an image. The rate limits and the token budget live in memory (ADR-029), so a second replica would double them.

The service runs on Railway's free plan, Leonardo's choice for now. Its settings live in Railway: Dockerfile path `backend/Dockerfile`, health check `/health` with 120 seconds, watch paths `backend/app`, the two dependency files, the Dockerfile and `content/`, and the variables of `backend/.env.example`.

**Alternatives considered:** Railway's configuration files (`railway.json` is retired on 2027-01-01 and new services can't use it; its replacement needs an npm package and a manual apply, too much for one service with six settings); the Hobby plan, at USD 5 a month (no sleeping, and a custom domain for the API); Railpack, Railway's automatic builder (no file to maintain, but it builds from one directory and only runs on Railway); a copy of `content/` inside `backend/` (two copies of the facts to keep in step); Google Cloud Run, which can cost nothing at this load (it stops idle instances, so the limits would have to move to a shared store first).

**Trade-offs:** on the free plan the API sleeps after 5 to 10 idle minutes, so the first visitor waits for it to start, and the counters in memory start again from zero each time. What caps the cost for good is OpenAI's prepaid credit, with automatic recharge off. The free plan gives a container no custom domain, so the site calls Railway's own address. The base image and uv versions are pinned in the Dockerfile and updated by hand. Building the image makes the backend job of CI a little longer.

## ADR-041 · A portfolio page next to the chat-first one

*Accepted · 2026-12-21*

**Decision:** the main page, `/`, shows the whole CV in sections (experience, projects, skills, education, contact) with the assistant beside it. The chat-first page moves to `/chat/`, with its design unchanged. Both read the same profile, use the same design tokens and share the chat's code, so a fact or a fix reaches both. It was built as a proposal at `/portfolio/` on 2026-12-18; Leonardo chose it as the main page on 2026-12-21.

**Why:** ADR-001 accepted that some recruiters won't type. This page gives them the full CV to scan, without asking. ADR-001 also rejected a chat widget in a corner, because the chat becomes an afterthought. Here it takes a column that stays in view, and every company and project has a button that asks about it. Two pages in one build made the comparison concrete before the decision.

**Alternatives considered:** dropping the chat-first page (its code is shared, so keeping it costs little); a separate app (two copies of the chat to maintain); a router (a dependency for two pages that don't share state); rendering the HTML at build time, so the CV shows without JavaScript (worth adding after launch: search engines would read the CV directly).

**Trade-offs:** two pages to keep working. The text is drawn by JavaScript, as on the main page, so only the title, the description and the structured data are in the HTML.

## ADR-042 · No messages through the chat until something delivers them

*Accepted · 2026-12-21*

**Decision:** the site goes live without taking messages. `CONTACT_MESSAGES` is off by default: the contact agent stays out of the graph, `POST /contact` isn't served, and a visitor who wants to leave a message gets Leonardo's email address and LinkedIn from the profile agent. The policies, prompts and suggestions offer those details instead of a message. The contact agent, its card and its evals stay, ready for an email provider (step 0.5).

**Why:** `POST /contact` accepts a message and sends nothing (ADR-022), so the site would have told a recruiter their message was sent when nobody received it. An email address reaches him today, with no provider to set up.

**Alternatives considered:** wiring an email provider first (one more account and key before launch); deleting the agent (it is finished and tested, and shows how a side effect stays behind the visitor's click, ADR-035).

**Trade-offs:** a visitor leaves the site to write to him. Evals run with the setting on, so that the contact cases keep their agent; unit tests cover the off state.

## ADR-043 · The site is published on GitHub Pages until there is a domain

*Accepted · 2026-12-21*

**Decision:** the site lives at <https://leohayequipo.github.io>, served by GitHub Pages from a repository that holds only the built files. `npm run publish:site` builds the current commit with the production addresses and replaces them. The API stays on Railway.

**Why:** Leonardo has no domain yet, and the launch shouldn't wait for one. Pages is free, serves HTTPS and puts the site at the root of an address that carries his GitHub name. The site is static, so moving to Hostinger later means building it with another address.

**Alternatives considered:** Hostinger's temporary address (it reads as unfinished on a CV); a subdomain of ServiME's domain (it ties a personal page to a company's site); serving the page from this repository at `/CV-BOT-IA/` (every path in the build would need that prefix).

**Trade-offs:** Pages can't send the headers of `frontend/public/.htaccess`, so another site could show this one in a frame. The Content-Security-Policy still applies, since it is a tag in the page. There are no accounts and nothing to approve with a click, so the risk is low. Publishing is a manual command.
