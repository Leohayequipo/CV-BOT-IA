"""Headers every API response carries, so a browser treats it only as the data it is (ADR-039).

A plain ASGI middleware, not Starlette's BaseHTTPMiddleware, so the answer stream of /chat goes
through untouched: only the first message of each response, which holds the headers, changes.
"""

from starlette.types import ASGIApp, Message, Receive, Scope, Send

SECURITY_HEADERS: dict[bytes, bytes] = {
    # Never guess a type: JSON and the event stream are never run as a script or a page
    b"x-content-type-options": b"nosniff",
    # No page of the API may be framed, and no address leaks to the sites it links to
    b"x-frame-options": b"DENY",
    b"referrer-policy": b"no-referrer",
    # Answers are personal to the question: no cache, shared or private, keeps them
    b"cache-control": b"no-store",
}


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                present = {name.lower() for name, _ in message.get("headers", [])}
                extra = [
                    (name, value) for name, value in SECURITY_HEADERS.items() if name not in present
                ]
                message["headers"] = [*message.get("headers", []), *extra]
            await send(message)

        await self._app(scope, receive, send_with_headers)
