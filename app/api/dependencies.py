"""API dependencies — authentication and tenant resolution."""

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.tenant import Tenant


async def get_current_tenant(
    x_api_key: str = Header(..., description="Tenant API key"),
    db: AsyncSession = Depends(get_db),
) -> Tenant:
    """Resolve and validate the tenant from the API key header."""
    stmt = select(Tenant).where(Tenant.api_key == x_api_key, Tenant.is_active == True)
    result = await db.execute(stmt)
    tenant = result.scalar_one_or_none()

    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API key",
        )

    return tenant
