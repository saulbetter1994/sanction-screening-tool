"""Tests for the screening pipeline logic."""

import json
import pytest

from app.agents.report_writer import generate_no_match_report


class TestNoMatchReport:
    def test_generates_report(self):
        entity_data = {
            "name": "Jane Doe",
            "entity_type": "Individual",
            "date_of_birth": "1990-01-01",
            "nationality": "US",
            "country": "United States",
        }
        l1_result = {"top_score": 0.2, "matches": []}
        report = generate_no_match_report(entity_data, l1_result)

        assert "SANCTIONS / PEP SCREENING REPORT" in report
        assert "Jane Doe" in report
        assert "NO MATCH" in report
        assert "Individual" in report
        assert "SCR-" in report
        assert "Disclaimer" in report

    def test_handles_missing_fields(self):
        entity_data = {"name": "Test Entity"}
        l1_result = {"top_score": 0.0}
        report = generate_no_match_report(entity_data, l1_result)

        assert "Test Entity" in report
        assert "N/A" in report  # Missing fields default to N/A

    def test_score_in_report(self):
        entity_data = {"name": "Test"}
        l1_result = {"top_score": 0.35}
        report = generate_no_match_report(entity_data, l1_result)

        assert "0.35" in report


class TestPipelineResultStructure:
    def test_pipeline_result_defaults(self):
        from app.services.pipeline import PipelineResult

        result = PipelineResult()
        assert result.status == "completed"
        assert result.classification == ""
        assert result.risk_level is None
        assert result.decision is None
        assert result.sar_recommended is False
        assert result.total_input_tokens == 0
        assert result.total_output_tokens == 0
