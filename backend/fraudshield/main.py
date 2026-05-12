from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fraudshield.config import settings
from fraudshield.db import init_db, close_db
from fraudshield.api.health import router as health_router
from fraudshield.api.auth import router as auth_router
from fraudshield.api.alerts import router as alerts_router
from fraudshield.api.transactions import router as transactions_router
from fraudshield.api.rules import router as rules_router
from fraudshield.api.dashboard import router as dashboard_router
import structlog

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting FraudShield...")
    await init_db()
    yield
    logger.info("Shutting down FraudShield...")
    await close_db()


def create_app() -> FastAPI:
    app = FastAPI(
        title="FraudShield API",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(alerts_router)
    app.include_router(transactions_router)
    app.include_router(rules_router)
    app.include_router(dashboard_router)

    return app


app = create_app()
