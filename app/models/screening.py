import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class ScreeningRequest(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "screening_requests"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), index=True
    )
    batch_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True, index=True
    )
    entity_type: Mapped[str] = mapped_column(String(20))  # individual/organisation/vessel
    entity_data: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(
        String(20), default="pending", index=True
    )  # pending/processing/completed/failed
    webhook_url: Mapped[Optional[str]] = mapped_column(
        String(2048), nullable=True
    )
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    tenant = relationship("Tenant", back_populates="screening_requests")
    result = relationship("ScreeningResult", back_populates="request", uselist=False)


class ScreeningResult(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "screening_results"

    request_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("screening_requests.id"), unique=True
    )

    # L1 results
    l1_classification: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True
    )  # no_match/true_match/potential_match/need_more_info
    l1_score: Mapped[Optional[float]] = mapped_column(Numeric(3, 2), nullable=True)
    l1_details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # L2 results
    l2_determination: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True
    )  # confirmed/false_positive/escalate
    l2_findings: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # MLRO assessment
    risk_level: Mapped[Optional[str]] = mapped_column(
        String(10), nullable=True
    )  # high/medium/low
    decision: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True
    )  # approve/reject/approve_with_conditions/escalate/file_sar

    # Report
    report_markdown: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    request = relationship("ScreeningRequest", back_populates="result")


class WebhookDelivery(Base, UUIDMixin, TimestampMixin):
    """Tracks webhook delivery attempts for batch completions."""

    __tablename__ = "webhook_deliveries"

    batch_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), index=True
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), index=True
    )
    url: Mapped[str] = mapped_column(String(2048))
    status: Mapped[str] = mapped_column(
        String(20), default="pending"
    )  # pending/delivered/failed
    attempts: Mapped[int] = mapped_column(default=0)
    last_attempt_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    response_status_code: Mapped[Optional[int]] = mapped_column(nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
