"""Screening API routes — submit and query screenings."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_tenant
from app.core.database import get_db
from app.models.screening import ScreeningRequest, ScreeningResult
from app.models.tenant import Tenant
from app.schemas.screening import (
    BatchCreatedResponse,
    BatchScreeningRequest,
    BatchStatusResponse,
    ScreeningCreateRequest,
    ScreeningCreatedResponse,
    ScreeningDetailResponse,
    ScreeningStatusResponse,
)
from app.workers.tasks import run_screening

router = APIRouter(prefix="/screen", tags=["screening"])


@router.post("", response_model=ScreeningCreatedResponse, status_code=201)
async def create_screening(
    body: ScreeningCreateRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """Submit a single entity for screening."""
    if tenant.credits_remaining <= 0:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Insufficient credits. Please top up your account.",
        )

    # Create screening request
    req = ScreeningRequest(
        tenant_id=tenant.id,
        entity_type=body.entity_type.value,
        entity_data=body.entity.model_dump(exclude_none=True),
        status="pending",
    )
    db.add(req)

    # Deduct credit
    tenant.credits_remaining -= 1
    await db.commit()
    await db.refresh(req)

    # Queue the task
    run_screening.delay(str(req.id))

    return ScreeningCreatedResponse(id=req.id)


@router.post("/batch", response_model=BatchCreatedResponse, status_code=201)
async def create_batch_screening(
    body: BatchScreeningRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """Submit multiple entities for screening in one batch."""
    count = len(body.entities)

    if tenant.credits_remaining < count:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Insufficient credits. Need {count}, have {tenant.credits_remaining}.",
        )

    batch_id = uuid.uuid4()
    screening_ids = []

    for item in body.entities:
        req = ScreeningRequest(
            tenant_id=tenant.id,
            batch_id=batch_id,
            entity_type=item.entity_type.value,
            entity_data=item.entity.model_dump(exclude_none=True),
            status="pending",
            webhook_url=body.webhook_url,
        )
        db.add(req)
        await db.flush()
        screening_ids.append(req.id)

    # Deduct credits
    tenant.credits_remaining -= count
    await db.commit()

    # Queue all tasks — each runs independently in parallel via Celery workers
    for sid in screening_ids:
        run_screening.delay(str(sid))

    return BatchCreatedResponse(
        batch_id=batch_id,
        total=count,
        screening_ids=screening_ids,
    )


@router.get("/{screening_id}", response_model=ScreeningDetailResponse)
async def get_screening(
    screening_id: uuid.UUID,
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """Get screening status and results."""
    req = await db.get(ScreeningRequest, screening_id)
    if not req or req.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Screening not found")

    # Load result if available
    result_stmt = select(ScreeningResult).where(
        ScreeningResult.request_id == screening_id
    )
    result = (await db.execute(result_stmt)).scalar_one_or_none()

    return ScreeningDetailResponse(
        id=req.id,
        batch_id=req.batch_id,
        entity_name=req.entity_data.get("name", ""),
        entity_type=req.entity_type,
        status=req.status,
        classification=result.l1_classification if result else None,
        risk_level=result.risk_level if result else None,
        decision=result.decision if result else None,
        l1_score=float(result.l1_score) if result and result.l1_score else None,
        l1_details=result.l1_details if result else None,
        l2_determination=result.l2_determination if result else None,
        l2_findings=result.l2_findings if result else None,
        report_markdown=result.report_markdown if result else None,
        created_at=req.created_at,
        completed_at=req.completed_at,
    )


@router.get("/{screening_id}/report")
async def get_report(
    screening_id: uuid.UUID,
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """Download the screening report as markdown."""
    req = await db.get(ScreeningRequest, screening_id)
    if not req or req.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Screening not found")

    result_stmt = select(ScreeningResult).where(
        ScreeningResult.request_id == screening_id
    )
    result = (await db.execute(result_stmt)).scalar_one_or_none()

    if not result or not result.report_markdown:
        raise HTTPException(status_code=404, detail="Report not available yet")

    from fastapi.responses import PlainTextResponse

    return PlainTextResponse(
        content=result.report_markdown,
        media_type="text/markdown",
    )


@router.get("/batch/{batch_id}", response_model=BatchStatusResponse)
async def get_batch_status(
    batch_id: uuid.UUID,
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """Get batch screening progress."""
    stmt = select(ScreeningRequest).where(
        ScreeningRequest.batch_id == batch_id,
        ScreeningRequest.tenant_id == tenant.id,
    )
    rows = (await db.execute(stmt)).scalars().all()

    if not rows:
        raise HTTPException(status_code=404, detail="Batch not found")

    # Count by status
    counts = {"completed": 0, "failed": 0, "pending": 0, "processing": 0}
    screenings = []
    for req in rows:
        counts[req.status] = counts.get(req.status, 0) + 1
        screenings.append(
            ScreeningStatusResponse(
                id=req.id,
                batch_id=req.batch_id,
                entity_name=req.entity_data.get("name", ""),
                entity_type=req.entity_type,
                status=req.status,
                created_at=req.created_at,
                completed_at=req.completed_at,
            )
        )

    return BatchStatusResponse(
        batch_id=batch_id,
        total=len(rows),
        **counts,
        screenings=screenings,
    )
