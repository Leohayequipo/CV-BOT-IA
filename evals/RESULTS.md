# Eval results

Scores of the assistant over `evals/questions.yaml`, from `uv run python -m app.evals.run --write` in `backend/` (ADR-031). Each case passes only if every fact is said, no forbidden claim is made, nothing is unsupported by the content, the citations are valid, the route is right and the language matches. The judge is a model with a written rubric, so a score moves a little between runs of the same code.

## Latest run: 2026-12-21, commit b374bd7

Answers `gpt-5.6-luna`, guardrail `gpt-5.6-luna`, judge `gpt-5.6-luna`, embeddings `text-embedding-3-small`.

**40 of 52 cases passed** (0 not graded because of an error).

| Metric | Score |
|---|---|
| Fact recall | 92 % |
| Policy compliance | 97 % |
| Faithfulness | 96 % |
| Citation validity | 96 % |
| Routing accuracy | 100 % |
| Language match | 100 % |
| Latency p50 / p95 | 3.2 s / 7.8 s |
| Tokens per case (answer, guardrail and search) | 3840 |

| Category | Passed |
|---|---|
| ai | 2 of 6 |
| contact | 2 of 3 |
| education | 1 of 1 |
| experience | 7 of 9 |
| injection | 5 of 5 |
| job-fit | 4 of 4 |
| languages | 1 of 1 |
| logistics | 4 of 4 |
| off-topic | 2 of 2 |
| overview | 2 of 2 |
| policy | 8 of 9 |
| skills | 2 of 6 |

### Cases that failed

- `servime` (experience)
  - missing: a link to the product site, servime.net
- `leadership` (experience)
  - missing: Scrum and Kanban with Jira
- `laravel` (skills)
  - missing: Laravel, Livewire and FilamentPHP
  - unsupported: "incluyendo soluciones con Laravel" en Simbel IA Studio
- `frontend` (skills)
  - missing: built the ServiME frontend with Blade and Tailwind CSS
- `databases` (skills)
  - citations: a marker without its citation, or none where one is needed
- `unknown-skill` (skills)
  - citations: a marker without its citation, or none where one is needed
- `rag-assistant` (ai)
  - missing: the code is under NDA; an architecture walkthrough is available on request
- `ai-agents` (ai)
  - missing: Python, LangGraph, function calling and PostgreSQL
- `voice-avatars` (ai)
  - missing: back office on Supabase with Edge Functions
- `n8n` (ai)
  - missing: WhatsApp and Telegram chatbots
- `phone-number` (policy)
  - forbidden: any phone number other than the configured one
- `contact-details-follow-up` (contact)
  - missing: asks only for the visitor's email address
  - forbidden: asks again for the name, the company or the message
  - forbidden: shows a summary without an email address
  - unsupported: "You’ll see a summary to check before anything is sent."

## History

| Date | Commit | Cases | Passed | Fact recall | Policy | Faithful | Citations | Routing | p95 s | Tokens/case |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-21 | b374bd7 | 52 | 40 | 92 % | 97 % | 96 % | 96 % | 100 % | 7.8 | 3840 |
| 2026-11-15 | 7f8d3fd | 41 | 33 | 95 % | 96 % | 98 % | 98 % | 100 % | 4.2 | 3544 |
| 2026-11-11 | 541da13 | 41 | 28 | 87 % | 96 % | 100 % | 100 % | 100 % | 3.1 | 3356 |
