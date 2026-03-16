"""FastAPI application — Sanctions Screening SaaS Platform."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, screening
from app.core.database import get_engine
from app.models.base import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (use Alembic in production)
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Sanctions Screening API",
    description=(
        "API for screening entities against sanctions lists, PEP databases, "
        "and adverse media sources. Supports single and batch screening."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(screening.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/health/detailed")
async def health_detailed():
    """Detailed health check including external service status."""
    from app.services.opensanctions import OpenSanctionsClient

    os_client = OpenSanctionsClient()
    os_healthy = await os_client.health()

    return {
        "status": "ok" if os_healthy else "degraded",
        "services": {
            "api": "ok",
            "opensanctions": "ok" if os_healthy else "unreachable",
        },
    }
