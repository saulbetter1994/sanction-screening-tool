"""Screening pipeline — orchestrates the full screening workflow.

Each screening follows: Validate → L1 → (L2 → Report → MLRO) or (Short Report)
"""

import json
import logging
from dataclasses import asdict, dataclass, field
from typing import Any

from app.agents.deputy_mlro import DeputyMLROAgent
from app.agents.l1_screening import L1ScreeningAgent
from app.agents.l2_osint import L2OsintAgent
from app.agents.report_writer import ReportWriterAgent, generate_no_match_report
from app.services.web_search import brave_search

logger = logging.getLogger(__name__)


@dataclass
class PipelineResult:
    status: str = "completed"  # completed / failed
    classification: str = ""  # no_match / true_match / potential_match / need_more_info
    risk_level: str | None = None
    decision: str | None = None
    sar_recommended: bool = False
    report_markdown: str = ""
    l1_details: dict[str, Any] = field(default_factory=dict)
    l2_findings: dict[str, Any] | None = None
    l1_score: float = 0.0
    l2_determination: str | None = None
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    error: str | None = None


async def run_screening_pipeline(
    entity_type: str, entity_data: dict
) -> PipelineResult:
    """Run the complete screening pipeline for a single entity."""
    result = PipelineResult()

    try:
        # === Stage 1: L1 Screening ===
        logger.info("Starting L1 screening for: %s", entity_data.get("name", "?"))
        l1_agent = L1ScreeningAgent()
        l1_result = await l1_agent.screen(entity_type, entity_data)

        result.classification = l1_result.classification
        result.l1_score = l1_result.top_score
        result.l1_details = {
            "classification": l1_result.classification,
            "top_score": l1_result.top_score,
            "matches": l1_result.matches[:5],
            "reasoning": l1_result.reasoning,
        }
        result.total_input_tokens += l1_result.input_tokens
        result.total_output_tokens += l1_result.output_tokens

        # === Fast path: No Match ===
        if l1_result.classification == "no_match":
            logger.info("L1 result: NO MATCH — generating short report")
            result.report_markdown = generate_no_match_report(
                entity_data, result.l1_details
            )
            result.decision = "clear"
            return result

        # === Need More Info ===
        if l1_result.classification == "need_more_info":
            logger.info("L1 result: NEED MORE INFO")
            result.status = "completed"
            result.decision = "need_more_info"
            return result

        # === Stage 2: L2 OSINT Investigation ===
        logger.info(
            "L1 result: %s (score %.2f) — starting L2 OSINT",
            l1_result.classification,
            l1_result.top_score,
        )
        l2_agent = L2OsintAgent(web_search_fn=brave_search)
        l2_result = await l2_agent.investigate(entity_data, result.l1_details)

        result.l2_determination = l2_result.determination
        result.l2_findings = {
            "determination": l2_result.determination,
            "reasoning": l2_result.reasoning,
            "red_flags": l2_result.red_flags,
            "pep_findings": l2_result.pep_findings,
            "adverse_media": l2_result.adverse_media,
            "identity_verification": l2_result.identity_verification,
        }
        result.total_input_tokens += l2_result.input_tokens
        result.total_output_tokens += l2_result.output_tokens

        # === Stage 3: Report Writing ===
        report_type_map = {
            "confirmed": "true_match",
            "false_positive": "false_positive",
            "escalate": "escalation",
        }
        report_type = report_type_map.get(l2_result.determination, "escalation")

        logger.info("L2 determination: %s — writing %s report", l2_result.determination, report_type)
        report_agent = ReportWriterAgent()
        report_result = await report_agent.write_report(
            report_type=report_type,
            entity_data=entity_data,
            l1_result=result.l1_details,
            l2_result=result.l2_findings,
        )
        result.report_markdown = report_result.markdown
        result.total_input_tokens += report_result.input_tokens
        result.total_output_tokens += report_result.output_tokens

        # === Stage 4: Deputy MLRO (for true match and escalation only) ===
        if l2_result.determination in ("confirmed", "escalate"):
            logger.info("Running Deputy MLRO assessment")
            mlro_agent = DeputyMLROAgent()
            mlro_result = await mlro_agent.assess(result.report_markdown)

            result.risk_level = mlro_result.risk_level
            result.decision = mlro_result.decision
            result.sar_recommended = mlro_result.sar_recommended

            # Append MLRO assessment to report
            if mlro_result.assessment_markdown:
                result.report_markdown += "\n\n" + mlro_result.assessment_markdown

            result.total_input_tokens += mlro_result.input_tokens
            result.total_output_tokens += mlro_result.output_tokens
        else:
            # False positive
            result.risk_level = "low"
            result.decision = "clear_false_positive"

        logger.info(
            "Pipeline complete: classification=%s, risk=%s, decision=%s",
            result.classification,
            result.risk_level,
            result.decision,
        )

    except Exception as e:
        logger.exception("Pipeline failed")
        result.status = "failed"
        result.error = str(e)

    return result
