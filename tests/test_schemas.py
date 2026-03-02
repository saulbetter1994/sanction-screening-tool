"""Tests for Pydantic schemas — input validation."""

import pytest
from pydantic import ValidationError

from app.schemas.entity import EntityInput
from app.schemas.screening import ScreeningCreateRequest, BatchScreeningRequest, EntityType


class TestEntityInput:
    def test_minimal_input(self):
        entity = EntityInput(name="John Smith")
        assert entity.name == "John Smith"
        assert entity.date_of_birth is None

    def test_full_individual(self):
        entity = EntityInput(
            name="John Michael Smith",
            date_of_birth="1985-03-15",
            nationality="GB",
            country="United Kingdom",
            first_name="John",
            last_name="Smith",
            middle_name="Michael",
            gender="male",
            aliases=["Johnny Smith"],
        )
        assert entity.name == "John Michael Smith"
        assert entity.aliases == ["Johnny Smith"]

    def test_empty_name_rejected(self):
        with pytest.raises(ValidationError):
            EntityInput(name="")

    def test_vessel_input(self):
        entity = EntityInput(
            name="MV Ocean Star",
            imo_number="9876543",
            flag="Panama",
            mmsi="123456789",
        )
        assert entity.imo_number == "9876543"


class TestScreeningRequest:
    def test_individual_request(self):
        req = ScreeningCreateRequest(
            entity_type=EntityType.individual,
            entity=EntityInput(name="John Smith", nationality="GB"),
        )
        assert req.entity_type == EntityType.individual

    def test_batch_request(self):
        batch = BatchScreeningRequest(
            entities=[
                ScreeningCreateRequest(
                    entity_type=EntityType.individual,
                    entity=EntityInput(name="John Smith"),
                ),
                ScreeningCreateRequest(
                    entity_type=EntityType.organisation,
                    entity=EntityInput(name="Acme Corp", jurisdiction="US"),
                ),
            ]
        )
        assert len(batch.entities) == 2

    def test_batch_empty_rejected(self):
        with pytest.raises(ValidationError):
            BatchScreeningRequest(entities=[])

    def test_entity_exclude_none(self):
        entity = EntityInput(name="Test", nationality="GB")
        dumped = entity.model_dump(exclude_none=True)
        assert "name" in dumped
        assert "nationality" in dumped
        assert "date_of_birth" not in dumped
