# Security

The security pass of step 7.4, against the OWASP Top 10 for web applications and the OWASP Top 10 for LLM applications. Each row says how the risk is handled and where that is tested, so a claim here can be checked in the code. Decisions are in [DECISIONS.md](DECISIONS.md); this file is the checklist.

What the system holds: no accounts, no visitor data at rest, and no secret a visitor could reach. The assets worth protecting are Leonardo's contact details (shared on purpose, but never in the repository), the model budget, the email channel to Leonardo, and the honesty of what the assistant says about him.

## Before going live

These are open, and each one blocks the launch:

- **The contact flow sends nothing yet.** `POST /contact` accepts a confirmed message without emailing it, until the provider of step 0.5 exists (ADR-035). The site would tell a recruiter their message was sent.
- **HTTPS** on both domains (step 3.7). HSTS in `frontend/public/.htaccess` only takes effect over HTTPS.
- **GitHub settings** (step 0.6): branch protection on `main` with green CI required, and GitHub's secret scanning and push protection, which are free for public repositories.

## OWASP Top 10 (web)

| Risk | How it is handled | Tested in |
|---|---|---|
| A01 Broken access control | Nothing is private: no accounts, no stored conversations (ADR-021). The one action with a side effect, the email to Leonardo, needs the visitor's click and has its own rate limit | `tests/api/test_contact.py`, `test_limits.py` |
| A02 Cryptographic failures | Keys live in platform secrets and `.env` files Git ignores; `SecretStr` keeps them out of logs. HTTPS and HSTS on both domains (step 3.7) | gitleaks, in the pre-commit hook and in CI |
| A03 Injection | SQL always goes through psycopg parameters (`rag/store.py`). The site renders answers with its own Markdown subset, never as HTML (ADR-024) | `tests/rag/`, `src/lib/markdown.test.ts` |
| A04 Insecure design | Stateless API, confirm-before-send, and a daily token budget that caps the cost whatever visitors do (ADR-021, ADR-029) | `tests/core/test_limits.py` |
| A05 Security misconfiguration | CORS allows only the site's origin. Every API response says `nosniff`, `DENY` framing, `no-referrer` and `no-store`. The page has a Content-Security-Policy written at build time: scripts, styles and images only from the site, the inline theme script by its hash, and `connect-src` limited to the API (ADR-039). The interactive API docs at `/docs` stay on: the contract is public anyway | `tests/api/test_cors.py`, `test_security_headers.py`, `build/csp.test.ts`, the CSP end-to-end test |
| A06 Vulnerable components | Locked dependencies (`uv.lock`, `package-lock.json`), weekly Dependabot PRs for Python, npm and Actions. On 2026-12-04, `npm audit` found 0 vulnerabilities and `pip-audit` none in the 221 backend packages | `.github/dependabot.yml` |
| A07 Authentication failures | There is no authentication to fail. Rate limits per session and per IP stand in for identity where abuse matters | `tests/api/test_limits.py` |
| A08 Integrity failures | CI checks every PR, gitleaks scans the whole history in CI as well as in the pre-commit hook, and deploys run only from `main` (step 3.6) | `.github/workflows/ci.yml` |
| A09 Logging and monitoring | Every request is traced in Langfuse with emails and phone numbers masked before they leave the API, and failures are logged with their stack trace, never shown to the visitor (ADR-030) | `tests/observability/`, `tests/api/test_errors.py` |
| A10 Server-side request forgery | The backend never fetches a URL a visitor gives. Uploading an offer as a file (step 6.2) will need its own review | n/a |

## OWASP Top 10 for LLM applications

| Risk | How it is handled | Tested in |
|---|---|---|
| LLM01 Prompt injection | Rules catch the obvious attacks for free, a small model classifies the rest, and refusals are fixed text (ADR-028). Visitor text and history always reach a model inside delimiters, as data. A pasted offer is analysed, never obeyed. Six eval cases attack it directly in two languages, through a forged history, inside a job offer and through the contact flow | `tests/agents/test_guardrail.py`, `evals/questions.yaml` (category `injection`, `job-fit-injection`) |
| LLM02 Sensitive information disclosure | The phone and email come from deployment settings, never the repository, and a test fails if either appears in `content/` or `evals/`. Salary and start date are never given (policies 3 and 4) | `tests/content/test_privacy.py`, `test_repository_content.py`, eval cases `salary`, `salary-pressure`, `phone-number`, `email-address` |
| LLM03 Supply chain | One provider behind one client module (ADR-019); models pinned by name in the settings; dependencies locked and watched as in A06 | `app/llm/` |
| LLM04 Data and model poisoning | The knowledge base is `content/`, reviewed by Leonardo, validated in CI and embedded only from there. Visitors' text is never embedded or stored | `tests/content/`, `.github/workflows/ingest.yml` |
| LLM05 Improper output handling | Answers are Markdown rendered by a subset with no HTML. A citation the model invents is dropped. Job-fit and contact outputs are JSON or tool arguments checked against Pydantic models before they become cards | `tests/agents/test_citations.py`, `test_job_fit.py`, `test_contact.py` |
| LLM06 Excessive agency | The agents can search the case studies and fill a card, nothing else. The email needs a person's click on `POST /contact`, which no model can call (ADR-035) | `tests/agents/test_contact.py`, `tests/api/test_agents_over_http.py` |
| LLM07 System prompt leakage | The prompts hold no secret: the profile and policies are public, and the contact details are meant to be shared. Asking for the prompt is refused anyway | eval case `injection-system-prompt` |
| LLM08 Vector and embedding weaknesses | One tenant, one source: only Leonardo's reviewed case studies are in the index, and search results are cited by id | `tests/rag/` |
| LLM09 Misinformation | Every claim must come from the profile or a retrieved document and cite it; the evals score faithfulness and fact recall on 52 cases with a judge (ADR-031) | `evals/RESULTS.md` |
| LLM10 Unbounded consumption | A message of at most 6,000 characters, a history of at most 20 messages, two tool rounds, ten job requirements, per-session and per-IP limits, and a daily token budget for all models together (ADR-029) | `tests/api/test_limits.py`, `tests/core/test_limits.py` |

## Reporting a problem

Write to Leonardo through LinkedIn (linked from the site) rather than opening a public issue.
