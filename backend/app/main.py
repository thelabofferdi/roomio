import logging
import logging.config
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine
from app.core.exceptions import register_exception_handlers
from app.routers import users, housing, favorites, carpools, notifications, chat, uploads, verification

# ── Structured JSON logging ──────────────────────────────────────────────────
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "format": '{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}',
        }
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "json"},
    },
    "root": {"level": "INFO", "handlers": ["console"]},
    "loggers": {
        "roomio": {"level": "INFO", "handlers": ["console"], "propagate": False},
        "uvicorn.access": {"level": "INFO", "handlers": ["console"], "propagate": False},
    },
}
logging.config.dictConfig(LOGGING)
logger = logging.getLogger("roomio")

# ── Rate limiter ─────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address, default_limits=["200/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Roomio API starting up")
    yield
    await engine.dispose()
    logger.info("Roomio API shut down")


app = FastAPI(title="Roomio API", version="1.0.0", lifespan=lifespan)

# ── Middleware ────────────────────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Exception handlers ────────────────────────────────────────────────────────
register_exception_handlers(app)

# ── Static files ──────────────────────────────────────────────────────────────
for folder in ["uploads/avatars", "uploads/housing", "uploads/documents"]:
    os.makedirs(folder, exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# ── Routers ───────────────────────────────────────────────────────────────────
PREFIX = "/api/v1"
app.include_router(users.router, prefix=PREFIX)
app.include_router(housing.router, prefix=PREFIX)
app.include_router(favorites.router, prefix=PREFIX)
app.include_router(carpools.router, prefix=PREFIX)
app.include_router(notifications.router, prefix=PREFIX)
app.include_router(chat.router, prefix=PREFIX)
app.include_router(uploads.router, prefix=PREFIX)
app.include_router(verification.router, prefix=PREFIX)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health():
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return {"status": "ok", "db": "ok", "app": "Roomio API"}
    except Exception as e:
        logger.error(f"Health check DB failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "db": "unreachable", "app": "Roomio API"},
        )
