"""Tests for webhook callback functionality."""

import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
import pytest_asyncio
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.models.base import Base
from app.models.screening import ScreeningRequest, ScreeningResult, WebhookDelivery
from app.models.tenant import Tenant
from app.schemas.screening import (
    BatchScreeningRequest,
    EntityType,
    ScreeningCreateRequest,
    WebhookPayload,
    WebhookScreeningResult,
)
from app.schemas.entity import EntityInput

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


# --- Schema validation tests ---


class TestWebhookUrlValidation:
    def test_valid_https_url(self):
        batch = BatchScreeningRequest(
            entities=[
                ScreeningCreateRequest(
                    entity_type=EntityType.individual,
                    entity=EntityInput(name="John Smith"),
                ),
            ],
            webhook_url="https://example.com/webhook",
        )
        assert batch.webhook_url == "https://example.com/webhook"

    def test_valid_http_url(self):
        batch = BatchScreeningRequest(
            entities=[
                ScreeningCreateRequest(
                    entity_type=EntityType.individual,
                    entity=EntityInput(name="John Smith"),
                ),
            ],
            webhook_url="http://localhost:8080/callback",
        )
        assert batch.webhook_url == "http://localhost:8080/callback"

    def test_none_webhook_url(self):
        batch = BatchScreeningRequest(
            entities=[
                ScreeningCreateRequest(
                    entity_type=EntityType.individual,
                    entity=EntityInput(name="John Smith"),
                ),
            ],
            webhook_url=None,
        )
        assert batch.webhook_url is None

    def test_missing_webhook_url_defaults_to_none(self):
        batch = BatchScreeningRequest(
            entities=[
                ScreeningCreateRequest(
                    entity_type=EntityType.individual,
                    entity=EntityInput(name="John Smith"),
                ),
            ],
        )
        assert batch.webhook_url is None

    def test_invalid_scheme_rejected(self):
        with pytest.raises(ValidationError, match="webhook_url must start with"):
            BatchScreeningRequest(
                entities=[
                    ScreeningCreateRequest(
                        entity_type=EntityType.individual,
                        entity=EntityInput(name="John Smith"),
                    ),
                ],
                webhook_url="ftp://example.com/webhook",
            )

    def test_no_scheme_rejected(self):
        with pytest.raises(ValidationError, match="webhook_url must start with"):
            BatchScreeningRequest(
                entities=[
                    ScreeningCreateRequest(
                        entity_type=EntityType.individual,
                        entity=EntityInput(name="John Smith"),
                    ),
                ],
                webhook_url="example.com/webhook",
            )


# --- Payload schema tests ---


class TestWebhookPayload:
    def test_payload_serialization(self):
        payload = WebhookPayload(
            batch_id=uuid.uuid4(),
            total=3,
            completed=2,
            failed=1,
            screenings=[
                WebhookScreeningResult(
                    id=uuid.uuid4(),
                    entity_name="John Smith",
                    entity_type="individual",
                    status="completed",
                    classification="true_match",
                    risk_level="high",
                    decision="reject",
                    l1_score=0.95,
                ),
                WebhookScreeningResult(
                    id=uuid.uuid4(),
                    entity_name="Acme Corp",
                    entity_type="organisation",
                    status="completed",
                    classification="no_match",
                ),
                WebhookScreeningResult(
                    id=uuid.uuid4(),
                    entity_name="MV Star",
                    entity_type="vessel",
                    status="failed",
                    error_message="Pipeline timeout",
                ),
            ],
            completed_at=datetime.now(timezone.utc),
        )
        data = payload.model_dump(mode="json")
        assert data["event"] == "batch.completed"
        assert data["total"] == 3
        assert data["completed"] == 2
        assert data["failed"] == 1
        assert len(data["screenings"]) == 3

    def test_default_event_type(self):
        payload = WebhookPayload(
            batch_id=uuid.uuid4(),
            total=1,
            completed=1,
            failed=0,
            screenings=[],
            completed_at=datetime.now(timezone.utc),
        )
        assert payload.event == "batch.completed"


# --- Model tests ---


class TestWebhookDeliveryModel:
    @pytest.mark.asyncio
    async def test_create_delivery_record(self, db_session: AsyncSession, tenant: Tenant):
        batch_id = uuid.uuid4()
        delivery = WebhookDelivery(
            batch_id=batch_id,
            tenant_id=tenant.id,
            url="https://example.com/webhook",
            status="pending",
        )
        db_session.add(delivery)
        await db_session.commit()
        await db_session.refresh(delivery)

        assert delivery.id is not None
        assert delivery.batch_id == batch_id
        assert delivery.status == "pending"
        assert delivery.attempts == 0

    @pytest.mark.asyncio
    async def test_screening_request_webhook_url(self, db_session: AsyncSession, tenant: Tenant):
        req = ScreeningRequest(
            tenant_id=tenant.id,
            batch_id=uuid.uuid4(),
            entity_type="individual",
            entity_data={"name": "John Smith"},
            status="pending",
            webhook_url="https://example.com/hook",
        )
        db_session.add(req)
        await db_session.commit()
        await db_session.refresh(req)

        assert req.webhook_url == "https://example.com/hook"


# --- Batch completion check tests ---


class TestBatchCompletionCheck:
    @pytest.mark.asyncio
    async def test_batch_not_complete_when_pending(self, db_session: AsyncSession, tenant: Tenant):
        """Webhook should not fire if any screening is still pending."""
        from app.workers.tasks import _check_batch_complete

        batch_id = uuid.uuid4()
        webhook_url = "https://example.com/webhook"

        for status in ("completed", "pending"):
            req = ScreeningRequest(
                tenant_id=tenant.id,
                batch_id=batch_id,
                entity_type="individual",
                entity_data={"name": "Test"},
                status=status,
                webhook_url=webhook_url,
            )
            db_session.add(req)
        await db_session.commit()

        with patch("app.workers.tasks.deliver_webhook") as mock_task:
            mock_task.delay = MagicMock()
            await _check_batch_complete(db_session, batch_id, webhook_url, tenant.id)
            mock_task.delay.assert_not_called()

    @pytest.mark.asyncio
    async def test_batch_complete_fires_webhook(self, db_session: AsyncSession, tenant: Tenant):
        """Webhook should fire when all screenings are completed/failed."""
        from app.workers.tasks import _check_batch_complete

        batch_id = uuid.uuid4()
        webhook_url = "https://example.com/webhook"

        for status in ("completed", "completed", "failed"):
            req = ScreeningRequest(
                tenant_id=tenant.id,
                batch_id=batch_id,
                entity_type="individual",
                entity_data={"name": "Test"},
                status=status,
                webhook_url=webhook_url,
            )
            db_session.add(req)
        await db_session.commit()

        with patch("app.workers.tasks.deliver_webhook") as mock_task:
            mock_task.delay = MagicMock()
            await _check_batch_complete(db_session, batch_id, webhook_url, tenant.id)
            mock_task.delay.assert_called_once_with(
                str(batch_id), webhook_url, str(tenant.id)
            )


# --- Webhook delivery tests ---


class TestWebhookDelivery:
    @pytest.mark.asyncio
    async def test_successful_delivery(self, db_session: AsyncSession, tenant: Tenant):
        """Successful webhook POST should record delivered status."""
        from app.workers.tasks import _deliver_webhook, _session_factory

        batch_id = uuid.uuid4()
        webhook_url = "https://example.com/webhook"

        # Create completed screening with result
        req = ScreeningRequest(
            tenant_id=tenant.id,
            batch_id=batch_id,
            entity_type="individual",
            entity_data={"name": "John Smith"},
            status="completed",
            webhook_url=webhook_url,
            completed_at=datetime.now(timezone.utc),
        )
        db_session.add(req)
        await db_session.flush()

        result = ScreeningResult(
            request_id=req.id,
            l1_classification="no_match",
            l1_score=0.15,
            risk_level="low",
            decision="approve",
        )
        db_session.add(result)
        await db_session.commit()

        # Mock the session factory and httpx
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status = MagicMock()

        with patch.object(
            type(db_session),
            "__aenter__",
            return_value=db_session,
        ):
            with patch("app.workers.tasks._session_factory", return_value=db_session):
                with patch("httpx.AsyncClient") as mock_client_cls:
                    mock_client = AsyncMock()
                    mock_client.post = AsyncMock(return_value=mock_response)
                    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
                    mock_client.__aexit__ = AsyncMock(return_value=False)
                    mock_client_cls.return_value = mock_client

                    result = await _deliver_webhook(
                        str(batch_id), webhook_url, str(tenant.id)
                    )

                    assert result["status"] == "delivered"
                    assert result["http_status"] == 200
                    mock_client.post.assert_called_once()

                    # Verify payload structure
                    call_args = mock_client.post.call_args
                    payload = call_args.kwargs["json"]
                    assert payload["event"] == "batch.completed"
                    assert payload["total"] == 1
                    assert payload["completed"] == 1
                    assert len(payload["screenings"]) == 1
                    assert payload["screenings"][0]["entity_name"] == "John Smith"
