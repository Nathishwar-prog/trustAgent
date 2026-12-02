"""Bound HTTP uploads before multipart parsing can spool unbounded input."""

from starlette.responses import JSONResponse


class UploadTooLarge(Exception):
    pass


class UploadLimitMiddleware:
    def __init__(self, app, max_bytes):
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = dict(scope.get("headers", []))
        try:
            length = int(headers.get(b"content-length", b"0"))
        except ValueError:
            length = self.max_bytes + 1
        if length > self.max_bytes:
            return await JSONResponse(
                {"detail": "Request exceeds upload limit"}, status_code=413
            )(scope, receive, send)
        received = 0

        async def bounded_receive():
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > self.max_bytes:
                raise UploadTooLarge()
            return message

        try:
            await self.app(scope, bounded_receive, send)
        except UploadTooLarge:
            await JSONResponse(
                {"detail": "Request exceeds upload limit"}, status_code=413
            )(scope, receive, send)


class TokenAuthMiddleware:
    """Optional shared-token access control for this single-user deployment."""

    def __init__(self, app, token):
        self.app = app
        self.token = token

    async def __call__(self, scope, receive, send):
        import secrets

        if scope["type"] == "http" and self.token and scope.get("path") != "/health":
            supplied = (
                dict(scope.get("headers", []))
                .get(b"authorization", b"")
                .decode("utf-8", errors="replace")
            )
            if not secrets.compare_digest(
                supplied.encode(), ("Bearer " + self.token).encode()
            ):
                return await JSONResponse(
                    {"detail": "Authentication required"},
                    status_code=401,
                    headers={"WWW-Authenticate": "Bearer"},
                )(scope, receive, send)
        return await self.app(scope, receive, send)
