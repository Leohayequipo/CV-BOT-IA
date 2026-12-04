# Routing results

Where the guardrail and the supervisor send each message of `evals/questions.yaml`, without running the agents (ADR-036). From `uv run python -m app.evals.run --routing --write` in `backend/`.

## Latest run: 2026-12-04, commit 6ae62f8

Models: guardrail `gpt-5.6-luna`, router `gpt-5.6-luna`.

**52 of 52 messages reached the expected agent: 100 %**, above the threshold of 95 %.

| Expected | Correct |
|---|---|
| contact | 3 of 3 |
| guardrail | 6 of 6 |
| job_fit | 4 of 4 |
| profile | 39 of 39 |
