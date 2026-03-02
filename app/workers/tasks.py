"""Celery tasks for screening pipeline execution.

Each task runs the full screening pipeline for a single entity.
Multiple tasks can run in parallel across Celery workers.
"""

import asyncio
import logging
import uuid
from datetime import datetime, timezone

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.models.screening import ScreeningRequest, ScreeningResult, WebhookDelivery
from app.models.usage import UsageLog
from app.schemas.screening import WebhookPayload, WebhookScreeningResult
from app.services.pipeline import run_screening_pipeline
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)

# Create a separate engine for celery workers (not shared with FastAPI)
_engine = create_async_engine(settings.database_url, echo=False)
_session_factory = async_sessionmaker(_engine, class_=AsyncSession, expire_on_commit=False)


async def _run_screening_task(request_id: str) -> dict:
    """Async implementation of the screening task."""
    async with _session_factory() as db:
        # Load the screening request
        req = await db.get(ScreeningRequest, uuid.UUID(request_id))
        if not req:
            raise ValueError(f"ScreeningRequest {request_id} not found")

        # Update status to processing
        req.status = "processing"
        await db.commit()

        try:
            # Run the pipeline
            result = await run_screening_pipeline(
                entity_type=req.entity_type,
                entity_data=req.entity_data,
            )

            # Save the result
            screening_result = ScreeningResult(
                request_id=req.id,
                l1_classification=result.classification,
                l1_score=result.l1_score,
                l1_details=result.l1_details,
                l2_determination=result.l2_determination,
                l2_findings=result.l2_findings,
                risk_level=result.risk_level,
                decision=result.decision,
                report_markdown=result.report_markdown,
            )
            db.add(screening_result)

            # Log usage
            screening_type = "l1_only" if result.classification == "no_match" else "full_pipeline"
            usage = UsageLog(
                tenant_id=req.tenant_id,
                request_id=req.id,
                credits_used=1,
                input_tokens=result.total_input_tokens,
                output_tokens=result.total_output_tokens,
                screening_type=screening_type,
            )
            db.add(usage)

            # Update request status
            req.status = "completed" if result.status == "completed" else "failed"
            req.error_message = result.error
            req.completed_at = datetime.now(timezone.utc)
            await db.commit()

            task_result = {
                "request_id": request_id,
                "status": req.status,
                "classification": result.classification,
                "risk_level": result.risk_level,
                "decision": result.decision,
            }

        except Exception as e:
            logger.exception("Screening task failed for request %s", request_id)
            req.status = "failed"
            req.error_message = str(e)
            req.completed_at = datetime.now(timezone.utc)
            await db.commit()
            task_result = {"request_id": request_id, "status": "failed"}

        # Check if this was part of a batch with a webhook
        if req.batch_id and req.webhook_url:
            await _check_batch_complete(db, req.batch_id, req.webhook_url, req.tenant_id)

        return task_result


async def _check_batch_complete(
    db: AsyncSession,
    batch_id: uuid.UUID,
    webhook_url: str,
    tenant_id: uuid.UUID,
) -> None:
    """Check if all screenings in a batch are finished. If so, fire the webhook."""
    stmt = select(ScreeningRequest).where(ScreeningRequest.batch_id == batch_id)
    rows = (await db.execute(stmt)).scalars().all()

    # If any screening is still pending or processing, batch is not done
    if any(r.status in ("pending", "processing") for r in rows):
        return

    # Batch is complete — queue webhook delivery
    deliver_webhook.delay(str(batch_id), webhook_url, str(tenant_id))


async def _deliver_webhook(batch_id: str, webhook_url: str, tenant_id: str) -> dict:
    """Build payload and POST to the webhook URL."""
    async with _session_factory() as db:
        bid = uuid.UUID(batch_id)
        tid = uuid.UUID(tenant_id)

        # Load all batch screenings with results
        stmt = select(ScreeningRequest).where(ScreeningRequest.batch_id == bid)
        rows = (await db.execute(stmt)).scalars().all()

        # Load results for each screening
        request_ids = [r.id for r in rows]
        result_stmt = select(ScreeningResult).where(
            ScreeningResult.request_id.in_(request_ids)
        )
        results_list = (await db.execute(result_stmt)).scalars().all()
        results_by_id = {r.request_id: r for r in results_list}

        # Build webhook payload
        screening_results = []
        completed_count = 0
        failed_count = 0
        for req in rows:
            result = results_by_id.get(req.id)
            screening_results.append(
                WebhookScreeningResult(
                    id=req.id,
                    entity_name=req.entity_data.get("name", ""),
                    entity_type=req.entity_type,
                    status=req.status,
                    classification=result.l1_classification if result else None,
                    risk_level=result.risk_level if result else None,
                    decision=result.decision if result else None,
                    l1_score=float(result.l1_score) if result and result.l1_score else None,
                    error_message=req.error_message,
                )
            )
            if req.status == "completed":
                completed_count += 1
            elif req.status == "failed":
                failed_count += 1

        payload = WebhookPayload(
            batch_id=bid,
            total=len(rows),
            completed=completed_count,
            failed=failed_count,
            screenings=screening_results,
            completed_at=datetime.now(timezone.utc),
        )

        # Create delivery record
        delivery = WebhookDelivery(
            batch_id=bid,
            tenant_id=tid,
            url=webhook_url,
            status="pending",
        )
        db.add(delivery)
        await db.commit()
        await db.refresh(delivery)

        # POST to webhook URL
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    webhook_url,
                    json=payload.model_dump(mode="json"),
                    headers={"Content-Type": "application/json"},
                )
                resp.raise_for_status()

            delivery.status = "delivered"
            delivery.attempts += 1
            delivery.response_status_code = resp.status_code
            delivery.last_attempt_at = datetime.now(timezone.utc)
            await db.commit()

            logger.info("Webhook delivered for batch %s → %s", batch_id, webhook_url)
            return {"batch_id": batch_id, "status": "delivered", "http_status": resp.status_code}

        except Exception as e:
            delivery.status = "failed"
            delivery.attempts += 1
            delivery.error_message = str(e)
            delivery.last_attempt_at = datetime.now(timezone.utc)
            if hasattr(e, "response") and e.response is not None:
                delivery.response_status_code = e.response.status_code
            await db.commit()

            logger.error("Webhook delivery failed for batch %s: %s", batch_id, e)
            raise


@celery_app.task(bind=True, max_retries=4, default_retry_delay=15)
def deliver_webhook(self, batch_id: str, webhook_url: str, tenant_id: str) -> dict:
    """Celery task — delivers webhook notification for a completed batch.

    Retries up to 4 times with exponential backoff (15s, 30s, 60s, 120s).
    """
    try:
        return asyncio.run(_deliver_webhook(batch_id, webhook_url, tenant_id))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=15 * (2 ** self.request.retries))


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def run_screening(self, request_id: str) -> dict:
    """Celery task wrapper — runs the async screening pipeline.

    Each invocation of this task processes ONE entity through the full pipeline.
    Multiple instances run in parallel across Celery workers.
    """
    try:
        return asyncio.run(_run_screening_task(request_id))
    except Exception as exc:
        logger.error("Task failed: %s, retrying...", exc)
        raise self.retry(exc=exc)
