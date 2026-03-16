"""Tests for API routes — uses FastAPI TestClient with in-memory SQLite."""

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import get_db
from app.core.security import generate_api_key
from app.main import app
from app.models.base import Base
from app.models.tenant import Tenant

# Use in-memory SQLite for tests
TEST_DB_URL = "sqlite+aiosqlite:///file::memory:?cache=shared&uri=true"


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(TEST_DB_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def tenant(db_session: AsyncSession):
    t = Tenant(
        name="Test Tenant",
        email="test@example.com",
        api_key="sk-scr-test-key-12345",
        credits_remaining=100,
    )
    db_session.add(t)
    await db_session.commit()
    await db_session.refresh(t)
    return t


@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_create_tenant(client: AsyncClient):
    resp = await client.post(
        "/api/v1/tenants",
        json={"name": "New Tenant", "email": "new@example.com"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "New Tenant"
    assert data["api_key"].startswith("sk-scr-")
    assert data["credits_remaining"] == 10


@pytest.mark.asyncio
async def test_get_tenant_info(client: AsyncClient, tenant: Tenant):
    resp = await client.get(
        "/api/v1/tenants/me",
        headers={"X-API-Key": tenant.api_key},
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Test Tenant"


@pytest.mark.asyncio
async def test_invalid_api_key(client: AsyncClient):
    resp = await client.get(
        "/api/v1/tenants/me",
        headers={"X-API-Key": "invalid-key"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_missing_api_key(client: AsyncClient):
    resp = await client.get("/api/v1/tenants/me")
    assert resp.status_code == 422  # Missing required header
