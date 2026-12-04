from typing import Any
from uuid import uuid4

import pytest
from httpx import AsyncClient

from app.api.security_headers import SECURITY_HEADERS


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("GET", "/health", None),
        (
            "POST",
            "/chat",
            {"message": "Who is he?", "history": [], "locale": "en", "session_id": str(uuid4())},
        ),
        ("POST", "/chat", {"message": ""}),  # an error response carries them too
    ],
)
async def test_every_response_carries_the_security_headers(
    client: AsyncClient, method: str, path: str, body: dict[str, Any] | None
) -> None:
    response = await client.request(method, path, json=body)

    for name, value in SECURITY_HEADERS.items():
        if name == b"cache-control" and path == "/chat" and response.status_code == 200:
            # The stream sets its own, which the middleware keeps
            assert response.headers["cache-control"] == "no-cache"
        else:
            assert response.headers[name.decode()] == value.decode()


async def test_the_answer_stream_still_arrives_whole(client: AsyncClient) -> None:
    body = {"message": "Who is he?", "history": [], "locale": "en", "session_id": str(uuid4())}

    response = await client.post("/chat", json=body)

    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.text.rstrip().splitlines()[-2] == "event: done"
