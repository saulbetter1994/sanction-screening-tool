"""Deputy MLRO Agent — reviews reports and provides risk assessment.

Uses Claude to assess risk, recommend decisions, and evaluate SAR triggers.
"""

import json
import logging
from dataclasses import dataclass, field
from typing import Any

from app.agents.base import BaseAgent
from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class MLROResult:
    risk_level: str = ""  # high / medium / low
    decision: str = ""  # approve / approve_with_conditions / reject / escalate_to_mlro / file_sar
    sar_recommended: bool = False
    conditions: list[str] = field(default_factory=list)
    monitoring: dict[str, str] = field(default_factory=dict)
    rationale: str = ""
    sar_narrative: str = ""
    assessment_markdown: str = ""
    input_tokens: int = 0
    output_tokens: int = 0


class DeputyMLROAgent(BaseAgent):
    agent_prompt_file = "deputy-mlro-agent.md"
    resource_files = ["report-templates.md", "red-flags.md", "pep-definitions.md"]
    model = settings.model_mlro

    async def assess(self, report_markdown: str) -> MLROResult:
        """Review a screening report and provide risk assessment."""
        user_msg = (
            "Review the following screening report and provide your Deputy MLRO assessment.\n\n"
            f"## Screening Report\n\n{report_markdown}\n\n"
            "Provide your assessment following the framework in your instructions.\n\n"
            "After your assessment, output a JSON block with structured results:\n"
            "```json\n"
            '{"risk_level": "high|medium|low", '
            '"decision": "approve|approve_with_conditions|reject|escalate_to_mlro|file_sar", '
            '"sar_recommended": true|false, '
            '"conditions": ["condition1", "condition2"], '
            '"monitoring": {"re_screening": "monthly|quarterly|semi_annual|annual", "transaction_monitoring": "yes|no"}, '
            '"rationale": "..."}\n'
            "```\n\n"
            "Then output the full Deputy MLRO Assessment section in markdown format "
            "following Template 6 from your instructions."
        )

        raw = await self.run(user_msg)
        parsed = json.loads(raw)
        text = parsed["text"]

        result = MLROResult(
            input_tokens=parsed.get("input_tokens", 0),
            output_tokens=parsed.get("output_tokens", 0),
        )

        # Parse structured JSON
        try:
            json_start = text.index("```json")
            json_end = text.index("```", json_start + 7)
            findings = json.loads(text[json_start + 7 : json_end].strip())
            result.risk_level = findings.get("risk_level", "medium")
            result.decision = findings.get("decision", "escalate_to_mlro")
            result.sar_recommended = findings.get("sar_recommended", False)
            result.conditions = findings.get("conditions", [])
            result.monitoring = findings.get("monitoring", {})
            result.rationale = findings.get("rationale", "")
        except (ValueError, json.JSONDecodeError):
            result.risk_level = "medium"
            result.decision = "escalate_to_mlro"
            result.rationale = "Could not parse structured assessment."

        # Extract the assessment markdown (everything after the JSON block)
        try:
            after_json = text[text.rindex("```") + 3 :].strip()
            if "DEPUTY MLRO ASSESSMENT" in after_json:
                result.assessment_markdown = after_json
            else:
                result.assessment_markdown = text
        except ValueError:
            result.assessment_markdown = text

        return result
