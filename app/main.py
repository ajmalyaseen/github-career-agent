import logging
import sqlite3
from contextlib import asynccontextmanager

import groq
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app.agent import open_agent
from app.api.routes import router
from app.core.config import settings
from app.core.messages import init_messages


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_messages()
    async with open_agent() as agent:
        app.state.agent = agent
        # FastAPI handles requests here until shutdown closes the agent connection.
        yield


app = FastAPI(title=settings.app_title, lifespan=lifespan)
# The browser keeps a signed session cookie. Chat messages stay in SQLite.
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret.get_secret_value(),
    session_cookie="chat_session",
    max_age=7 * 24 * 60 * 60,
    same_site="lax",
    https_only=settings.session_https_only,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    expose_headers=["Retry-After"],
)
logger = logging.getLogger(__name__)


# Any route can pass an uncaught Groq error to this handler.
@app.exception_handler(groq.APIError)
async def model_error(request: Request, exc: groq.APIError):
    logger.warning("Model request failed: %s", type(exc).__name__)
    if isinstance(exc, groq.APITimeoutError):
        return JSONResponse(
            {"detail": "The AI service timed out. Please retry."}, status_code=504
        )
    if isinstance(exc, groq.RateLimitError):
        return JSONResponse(
            {"detail": "AI rate limit reached. Please try again later."},
            status_code=429,
        )
    return JSONResponse(
        {"detail": "The AI service is unavailable. Please try again later."},
        status_code=503,
    )


@app.exception_handler(sqlite3.Error)
async def storage_error(request: Request, exc: sqlite3.Error):
    logger.error("Chat storage failed: %s", type(exc).__name__)
    return JSONResponse({"detail": "Chat storage is unavailable."}, status_code=503)


app.include_router(router)
