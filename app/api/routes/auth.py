"""Auth/Tenant management routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_tenant
from app.core.database import get_db
from app.core.security import generate_api_key
from app.models.tenant import Tenant
from app.models.usage import UsageLog
from app.schemas.screening import TenantCreateRequest, TenantResponse, UsageResponse

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.post("", response_model=TenantResponse, status_code=201)
async def create_tenant(
    body: TenantCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Create a new tenant and generate an API key.

    NOTE: In production, protect this endpoint with admin auth.
    """
    tenant = Tenant(
        name=body.name,
        email=body.email,
        api_key=generate_api_key(),
        credits_remaining=10,  # Free trial credits
    )
    db.add(tenant)
    await db.commit()
    await db.refresh(tenant)

    return TenantResponse(
        id=tenant.id,
        name=tenant.name,
        email=tenant.email,
        api_key=tenant.api_key,
        credits_remaining=tenant.credits_remaining,
        created_at=tenant.created_at,
    )


@router.get("/me", response_model=TenantResponse)
async def get_current_tenant_info(
    tenant: Tenant = Depends(get_current_tenant),
):
    """Get current tenant info."""
    return TenantResponse(
        id=tenant.id,
        name=tenant.name,
        email=tenant.email,
        api_key=tenant.api_key,
        credits_remaining=tenant.credits_remaining,
        created_at=tenant.created_at,
    )


@router.get("/me/usage", response_model=UsageResponse)
async def get_usage(
    tenant: Tenant = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    """Get usage statistics for the current tenant."""
    stmt = select(
        func.count(UsageLog.id),
        func.coalesce(func.sum(UsageLog.credits_used), 0),
        func.coalesce(func.sum(UsageLog.input_tokens), 0),
        func.coalesce(func.sum(UsageLog.output_tokens), 0),
    ).where(UsageLog.tenant_id == tenant.id)

    row = (await db.execute(stmt)).one()

    return UsageResponse(
        total_screenings=row[0],
        credits_used=row[1],
        credits_remaining=tenant.credits_remaining,
        total_input_tokens=row[2],
        total_output_tokens=row[3],
    )
