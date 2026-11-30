
from auth_routes import auth, COOKIE_NAME
import asyncio
import time
from collections import deque
import os
import secrets
import base64
import binascii

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class DeploymentSecurityMiddleware(BaseHTTPMiddleware):

    def __init__(self, app):
        super().__init__(app)

        self.demo_mode = (
            os.getenv("OMNIVISION_DEMO", "0") == "1"
        )

        self.username = os.getenv("OMNIVISION_USERNAME", "")
        self.password = os.getenv("OMNIVISION_PASSWORD", "")

        self.local_session_mode = (
            os.getenv("OMNIVISION_LOCAL_SESSION", "0") == "1"
        )

        self.ai_lock = asyncio.Lock()
        self.request_times = deque()

        self.max_requests = 300
        self.request_window = 60
        self.max_body_size = 21 * 1024 * 1024

        self.ai_routes = {
            "/api/gestures/frame",
            "/api/gestures/reset",
            "/api/detect",
            "/api/ocr",
            "/api/transcribe",
            "/api/voice/command",
            "/api/visual/analyze",
            "/api/visual/release",
        }

        if self.demo_mode and (
            not self.username or len(self.password) < 16
        ):
            raise RuntimeError(
                "Demo mode requires a username and "
                "a password of at least 16 characters."
            )

        self.allowed_api_routes = {
            ("POST", "/api/gestures/frame"),
            ("POST", "/api/gestures/reset"),
            ("GET", "/api/health"),
            ("GET", "/api/system"),
            ("GET", "/api/analytics"),
            ("GET", "/api/history"),
            ("GET", "/api/voice/commands"),
            ("GET", "/api/visual/prompts"),
            ("GET", "/api/visual/status"),
            ("GET", "/api/gestures/supported"),
            ("POST", "/api/detect"),
            ("POST", "/api/ocr"),
            ("POST", "/api/transcribe"),
            ("POST", "/api/voice/command"),
            ("POST", "/api/visual/analyze"),
            ("POST", "/api/visual/release"),
        }

    async def dispatch(self, request: Request, call_next):

        # Personal mode
        if not self.demo_mode:
            return await call_next(request)

                # Local authentication endpoint testing
        if (
            request.client is not None
            and request.client.host == "127.0.0.1"
            and request.headers.get("host") == "127.0.0.1:8000"
            and (request.method, request.url.path) in {
                ("POST", "/api/auth/login"),
                ("GET", "/api/auth/status"),
                ("POST", "/api/auth/logout"),
            }
        ):
            return await call_next(request)

        # Password authentication
        authorization = request.headers.get(
            "Authorization", ""
        )

        authenticated = False

        if authorization.startswith("Basic "):
            try:
                decoded = base64.b64decode(
                    authorization[6:],
                    validate=True
                ).decode("utf-8")

                username, password = decoded.split(":", 1)

                valid_user = secrets.compare_digest(
                    username.encode(),
                    self.username.encode()
                )

                valid_password = secrets.compare_digest(
                    password.encode(),
                    self.password.encode()
                )

                authenticated = valid_user and valid_password

            except (ValueError, UnicodeError, binascii.Error):
                pass

        if self.local_session_mode:
            if (
                request.client is None
                or request.client.host != "127.0.0.1"
                or request.headers.get("host") != "127.0.0.1:8000"
            ):
                return JSONResponse(
                    status_code=403,
                    content={"detail": "Local testing only"}
                )

            if request.method in ("GET", "HEAD") and (
                request.url.path == "/index.html"
                or request.url.path.startswith("/assets/")
            ):
                return await call_next(request)

            if request.method not in ("GET", "HEAD"):
                if request.headers.get("origin") != "http://127.0.0.1:8000":
                    return JSONResponse(
                        status_code=403,
                        content={"detail": "Invalid origin"}
                    )

            authenticated = auth.validate_session(
                request.cookies.get(COOKIE_NAME)
            )

        if not authenticated:

            if self.local_session_mode:
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Please sign in"},
                    headers={"Cache-Control": "no-store"}
                )
            return JSONResponse(
                status_code=401,
                content={"detail": "Authentication required"},
                headers={
                    "WWW-Authenticate":
                        'Basic realm="OmniVision AI"',
                    "Cache-Control": "no-store"
                }
            )

        # Guest permissions
        path = request.url.path
        method = request.method

        if path.startswith("/api/"):

            if (method, path) not in self.allowed_api_routes:
                return JSONResponse(
                    status_code=403,
                    content={
                        "detail": "Disabled in guest demo mode."
                    },
                    headers={"Cache-Control": "no-store"}
                )

        elif (
            method not in ("GET", "HEAD")
            or path in (
                "/docs",
                "/docs/oauth2-redirect",
                "/redoc",
                "/openapi.json"
            )
        ):
            return JSONResponse(
                status_code=403,
                content={
                    "detail": "Disabled in guest demo mode."
                },
                headers={"Cache-Control": "no-store"}
            )

        # AI request protection
        if path in self.ai_routes and method == "POST":

            # Upload size protection
            content_length = request.headers.get(
                "content-length"
            )

            if content_length is None:
                return JSONResponse(
                    status_code=411,
                    content={
                        "detail": "Content-Length required."
                    }
                )

            try:
                body_size = int(content_length)

                if body_size < 0:
                    raise ValueError()

            except ValueError:
                return JSONResponse(
                    status_code=400,
                    content={
                        "detail": "Invalid content length."
                    }
                )

            if body_size > self.max_body_size:
                return JSONResponse(
                    status_code=413,
                    content={
                        "detail": "Upload is too large."
                    }
                )

            # Request rate protection
            now = time.monotonic()

            while (
                self.request_times
                and now - self.request_times[0]
                >= self.request_window
            ):
                self.request_times.popleft()

            if len(self.request_times) >= self.max_requests:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Request limit reached."
                    },
                    headers={"Retry-After": "60"}
                )

            # Concurrent request protection
            if self.ai_lock.locked():
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "AI is busy. Please try again."
                    }
                )

            self.request_times.append(now)

            async with self.ai_lock:
                response = await call_next(request)

        else:
            response = await call_next(request)

        # Security headers
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-OmniVision-Demo"] = "1"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"

        return response
