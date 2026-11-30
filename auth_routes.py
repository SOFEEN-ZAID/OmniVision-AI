
import os
import json

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from auth_manager import AuthManager


router = APIRouter(prefix="/api/auth", tags=["Authentication"])

DEMO_MODE = os.getenv("OMNIVISION_DEMO", "0") == "1"

COOKIE_NAME = "omnivision_session"

auth = AuthManager(
    os.getenv("OMNIVISION_USERNAME", ""),
    os.getenv("OMNIVISION_PASSWORD", "")
)


def reply(data, status=200):
    return JSONResponse(
        content=data,
        status_code=status,
        headers={"Cache-Control": "no-store"}
    )


def local_request(request):
    return (
        request.client is not None
        and request.client.host in ("127.0.0.1", "::1")
        and request.headers.get("host") == "127.0.0.1:8000"
    )


def valid_origin(request):
    return (
        local_request(request)
        and request.headers.get("origin")
        == "http://127.0.0.1:8000"
    )


@router.post("/login")
async def login(request: Request):

    if not DEMO_MODE or not valid_origin(request):
        return reply({"detail": "Access denied"}, 403)

    if not auth.username or len(auth.password) < 16:
        return reply({"detail": "Authentication unavailable"}, 503)

    if request.headers.get("content-type", "").split(";")[0] != "application/json":
        return reply({"detail": "JSON required"}, 415)

    try:
        body = bytearray()

        async for chunk in request.stream():
            if len(body) + len(chunk) > 4096:
                return reply({"detail": "Request too large"}, 413)

            body.extend(chunk)

        data = json.loads(body)

        username = data.get("username", "")
        password = data.get("password", "")

        if not isinstance(username, str):
            raise ValueError()

        if not isinstance(password, str):
            raise ValueError()

        if len(username) > 100 or len(password) > 256:
            raise ValueError()

    except (ValueError, TypeError, AttributeError):
        return reply({"detail": "Invalid request"}, 400)

    with auth.lock:

        if not auth.login_allowed():
            response = reply(
                {"detail": "Too many login attempts"},
                429
            )

            response.headers["Retry-After"] = "300"
            return response

        if not auth.verify_credentials(username, password):
            auth.record_failed_login()

            return reply(
                {"detail": "Invalid username or password"},
                401
            )

        auth.clear_failed_logins()

        auth.logout(request.cookies.get(COOKIE_NAME))

        token = auth.create_session()

        if token is None:
            return reply(
                {"detail": "Session limit reached"},
                429
            )

    response = reply({
        "success": True,
        "authenticated": True
    })

    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=auth.session_duration,
        httponly=True,
        secure=False,
        samesite="strict",
        path="/"
    )

    return response


@router.get("/status")
async def auth_status(request: Request):

    if not local_request(request):
        return reply({"detail": "Access denied"}, 403)

    token = request.cookies.get(COOKIE_NAME)

    return reply({
        "demo_mode": DEMO_MODE,
        "authenticated": (
            not DEMO_MODE or auth.validate_session(token)
        )
    })


@router.post("/logout")
async def logout(request: Request):

    if not valid_origin(request):
        return reply({"detail": "Access denied"}, 403)

    token = request.cookies.get(COOKIE_NAME)

    auth.logout(token)

    response = reply({
        "success": True,
        "authenticated": False
    })

    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        samesite="strict"
    )

    return response
