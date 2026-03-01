"""Pydantic schemas for entity input validation."""

from pydantic import BaseModel, Field


class EntityInput(BaseModel):
    """Entity data for screening."""

    name: str = Field(..., min_length=1, description="Full legal name")
    date_of_birth: str | None = Field(None, description="YYYY-MM-DD or YYYY")
    nationality: str | None = Field(None, description="ISO country code or full name")
    country: str | None = Field(None, description="Country of domicile / registration")
    first_name: str | None = None
    last_name: str | None = None
    middle_name: str | None = None
    gender: str | None = None
    birth_place: str | None = None
    passport_number: str | None = None
    id_number: str | None = None
    address: str | None = None
    aliases: list[str] | None = None
    registration_number: str | None = None
    tax_number: str | None = None
    jurisdiction: str | None = None
    imo_number: str | None = None
    flag: str | None = None
    mmsi: str | None = None
    call_sign: str | None = None
    vessel_type: str | None = None
    tonnage: str | None = None
