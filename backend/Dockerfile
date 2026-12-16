# The API for Railway (ADR-040). Build it from the repository root, because the API reads content/:
#   docker build -f backend/Dockerfile -t cv-bot-api .

FROM python:3.13-slim-bookworm AS build
COPY --from=ghcr.io/astral-sh/uv:0.9.30 /uv /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /srv/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

FROM python:3.13-slim-bookworm
ENV PATH=/srv/backend/.venv/bin:$PATH PYTHONUNBUFFERED=1
# The same layout as the repository, which is how the API finds content/
WORKDIR /srv/backend
COPY --from=build /srv/backend/.venv .venv
COPY backend/app app
COPY content /srv/content
RUN useradd --system --no-create-home api
USER api
# Railway sets PORT and the commit; exec hands uvicorn the stop signal, so it ends answers cleanly
CMD ["sh", "-c", "GIT_SHA=${GIT_SHA:-${RAILWAY_GIT_COMMIT_SHA:-local}} exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8001}"]
