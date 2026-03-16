"""Pydantic schemas for screening API requests and responses."""

import uuid
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, field_validator

from app.schemas.entity import EntityInput


class EntityType(str, Enum):
    individual = "individual"
    organisation = "organisation"
    vessel = "vessel"


# --- Requests ---


class ScreeningCreateRequest(BaseModel):
    """Single entity screening request."""

    entity_type: EntityType
    entity: EntityInput


class BatchScreeningRequest(BaseModel):
    """Batch screening request — multiple entities."""

    entities: list[ScreeningCreateRequest] = Field(
        ..., min_length=1, max_length=500
    )
    webhook_url: str | None = Field(None, description="URL to POST results when complete")

    @field_validator("webhook_url")
    @classmethod
    def validate_webhook_url(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if not v.startswith(("https://", "http://")):
            raise ValueError("webhook_url must start with https:// or http://")
        if len(v) > 2048:
            raise ValueError("webhook_url must be 2048 characters or fewer")
        return v


# --- Responses ---


class ScreeningStatusResponse(BaseModel):
    id: uuid.UUID
    batch_id: uuid.UUID | None = None
    entity_name: str
    entity_type: str
    status: str
    classification: str | None = None
    risk_level: str | None = None
    decision: str | None = None
    l1_score: float | None = None
    created_at: datetime
    completed_at: datetime | None = None


class ScreeningDetailResponse(ScreeningStatusResponse):
    l1_details: dict | None = None
    l2_determination: str | None = None
    l2_findings: dict | None = None
    report_markdown: str | None = None


class BatchStatusResponse(BaseModel):
    batch_id: uuid.UUID
    total: int
    completed: int
    failed: int
    pending: int
    processing: int
    screenings: list[ScreeningStatusResponse]


class ScreeningCreatedResponse(BaseModel):
    id: uuid.UUID
    status: str = "pending"
    message: str = "Screening queued for processing"


class BatchCreatedResponse(BaseModel):
    batch_id: uuid.UUID
    total: int
    status: str = "pending"
    message: str = "Batch screening queued for processing"
    screening_ids: list[uuid.UUID]


# --- Tenant ---


class TenantCreateRequest(BaseModel):
    name: str = Field(..., min_length=1)
    email: str


class TenantResponse(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    api_key: str
    credits_remaining: int
    created_at: datetime


class UsageResponse(BaseModel):
    total_screenings: int
    credits_used: int
    credits_remaining: int
    total_input_tokens: int
    total_output_tokens: int


# --- Webhook ---


class WebhookScreeningResult(BaseModel):
    """Individual screening result within a webhook payload."""

    id: uuid.UUID
    entity_name: str
    entity_type: str
    status: str
    classification: str | None = None
    risk_level: str | None = None
    decision: str | None = None
    l1_score: float | None = None
    error_message: str | None = None


class WebhookPayload(BaseModel):
    """Payload POSTed to webhook_url when a batch completes."""

    event: str = "batch.completed"
    batch_id: uuid.UUID
    total: int
    completed: int
    failed: int
    screenings: list[WebhookScreeningResult]
    completed_at: datetime
