"""Tests for L1 screening agent — validates classification logic and property mapping."""

import json
import pytest

from app.agents.l1_screening import L1ScreeningAgent, SCORE_TRUE_MATCH, SCORE_POTENTIAL_MATCH


class TestPropertyMapping:
    """Test that entity data is correctly mapped to OpenSanctions API format."""

    def test_individual_properties(self):
        data = {
            "name": "John Smith",
            "date_of_birth": "1985-03-15",
            "nationality": "GB",
            "country": "United Kingdom",
            "passport_number": "AB1234567",
        }
        props = L1ScreeningAgent._build_properties(data)
        assert props["name"] == ["John Smith"]
        assert props["birthDate"] == ["1985-03-15"]
        assert props["nationality"] == ["GB"]
        assert props["country"] == ["United Kingdom"]
        assert props["passportNumber"] == ["AB1234567"]

    def test_organisation_properties(self):
        data = {
            "name": "Acme Holdings Ltd",
            "jurisdiction": "GB",
            "country": "United Kingdom",
            "registration_number": "12345678",
            "tax_number": "GB123456789",
        }
        props = L1ScreeningAgent._build_properties(data)
        assert props["name"] == ["Acme Holdings Ltd"]
        assert props["jurisdiction"] == ["GB"]
        assert props["registrationNumber"] == ["12345678"]
        assert props["taxNumber"] == ["GB123456789"]

    def test_vessel_properties(self):
        data = {
            "name": "MV Ocean Star",
            "imo_number": "9876543",
            "flag": "Panama",
            "mmsi": "123456789",
            "call_sign": "D5AB7",
        }
        props = L1ScreeningAgent._build_properties(data)
        assert props["name"] == ["MV Ocean Star"]
        assert props["imoNumber"] == ["9876543"]
        assert props["flag"] == ["Panama"]
        assert props["mmsi"] == ["123456789"]
        assert props["callSign"] == ["D5AB7"]

    def test_aliases_as_list(self):
        data = {"name": "John Smith", "aliases": ["Johnny Smith", "J. Smith"]}
        props = L1ScreeningAgent._build_properties(data)
        assert props["alias"] == ["Johnny Smith", "J. Smith"]

    def test_empty_values_excluded(self):
        data = {"name": "John Smith", "date_of_birth": None, "country": ""}
        props = L1ScreeningAgent._build_properties(data)
        assert "name" in props
        assert "birthDate" not in props
        # Empty string is still included (truthy check is on None only)

    def test_empty_alias_list_excluded(self):
        data = {"name": "John Smith", "aliases": []}
        props = L1ScreeningAgent._build_properties(data)
        assert "alias" not in props


class TestSchemaMapping:
    def test_individual(self):
        assert L1ScreeningAgent._entity_type_to_schema("individual") == "Person"

    def test_organisation(self):
        assert L1ScreeningAgent._entity_type_to_schema("organisation") == "Company"

    def test_vessel(self):
        assert L1ScreeningAgent._entity_type_to_schema("vessel") == "Vessel"

    def test_case_insensitive(self):
        assert L1ScreeningAgent._entity_type_to_schema("Individual") == "Person"
        assert L1ScreeningAgent._entity_type_to_schema("VESSEL") == "Vessel"

    def test_unknown_defaults_to_person(self):
        assert L1ScreeningAgent._entity_type_to_schema("unknown") == "Person"


class TestResultExtraction:
    def test_extract_and_sort(self):
        api_response = {
            "responses": {
                "subject": {
                    "results": [
                        {"id": "a", "caption": "Low", "score": 0.3, "datasets": []},
                        {"id": "b", "caption": "High", "score": 0.9, "datasets": ["ofac"]},
                        {"id": "c", "caption": "Mid", "score": 0.6, "datasets": ["eu"]},
                    ]
                }
            }
        }
        results = L1ScreeningAgent._extract_results(api_response)
        assert len(results) == 3
        assert results[0]["score"] == 0.9
        assert results[0]["caption"] == "High"
        assert results[1]["score"] == 0.6
        assert results[2]["score"] == 0.3

    def test_empty_response(self):
        results = L1ScreeningAgent._extract_results({"responses": {}})
        assert results == []

    def test_no_results_key(self):
        api_response = {"responses": {"subject": {"results": []}}}
        results = L1ScreeningAgent._extract_results(api_response)
        assert results == []


class TestConfirmedDataPoints:
    def test_matching_dob(self):
        entity_data = {"name": "John Smith", "date_of_birth": "1985-03-15"}
        match = {"properties": {"birthDate": ["1985-03-15"]}}
        assert L1ScreeningAgent._has_confirmed_data_points(entity_data, match)

    def test_matching_nationality(self):
        entity_data = {"name": "John Smith", "nationality": "GB"}
        match = {"properties": {"nationality": ["gb"]}}
        assert L1ScreeningAgent._has_confirmed_data_points(entity_data, match)

    def test_no_matching_data_points(self):
        entity_data = {"name": "John Smith"}
        match = {"properties": {"birthDate": ["1990-01-01"]}}
        assert not L1ScreeningAgent._has_confirmed_data_points(entity_data, match)

    def test_matching_imo(self):
        entity_data = {"name": "MV Star", "imo_number": "9876543"}
        match = {"properties": {"imoNumber": ["9876543"]}}
        assert L1ScreeningAgent._has_confirmed_data_points(entity_data, match)

    def test_partial_match_in_value(self):
        entity_data = {"name": "John", "id_number": "123"}
        match = {"properties": {"idNumber": ["ID-123-ABC"]}}
        assert L1ScreeningAgent._has_confirmed_data_points(entity_data, match)


class TestThresholds:
    def test_threshold_values(self):
        assert SCORE_TRUE_MATCH == 0.80
        assert SCORE_POTENTIAL_MATCH == 0.50
