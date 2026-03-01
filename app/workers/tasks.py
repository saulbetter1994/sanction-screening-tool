"""Celery tasks for screening pipeline execution.

Each task runs the full screening pipeline for a single entity.
Multiple tasks can run in parallel across Celery workers.
"""

import asyncio
import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.models.screening import ScreeningRequest, ScreeningResult
from app.models.usage import UsageLog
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

            return {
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
            raise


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
