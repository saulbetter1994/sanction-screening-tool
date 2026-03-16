"""Report Writer Agent — generates professional compliance reports.

Uses Claude to synthesise findings into formatted markdown reports.
Can use Haiku model as the task is mainly formatting/writing, not reasoning.
"""

import json
import logging
from dataclasses import dataclass
from typing import Any

from app.agents.base import BaseAgent
from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class ReportResult:
    report_type: str  # no_match / true_match / false_positive / escalation
    markdown: str = ""
    reference_number: str = ""
    input_tokens: int = 0
    output_tokens: int = 0


class ReportWriterAgent(BaseAgent):
    agent_prompt_file = "report-writer-agent.md"
    resource_files = ["report-templates.md"]
    model = settings.model_report

    async def write_report(
        self,
        report_type: str,
        entity_data: dict,
        l1_result: dict | None = None,
        l2_result: dict | None = None,
    ) -> ReportResult:
        """Generate a screening report."""
        parts = [
            f"Generate a **{report_type}** screening report.\n",
            f"## Subject Data\n```json\n{json.dumps(entity_data, indent=2, ensure_ascii=False)}\n```\n",
        ]

        if l1_result:
            parts.append(
                f"## L1 Screening Results\n```json\n{json.dumps(l1_result, indent=2, ensure_ascii=False)}\n```\n"
            )

        if l2_result:
            parts.append(
                f"## L2 OSINT Findings\n```json\n{json.dumps(l2_result, indent=2, ensure_ascii=False)}\n```\n"
            )

        parts.append(
            "Write the complete report following the appropriate template from your instructions. "
            "Output ONLY the report markdown, nothing else."
        )

        raw = await self.run("\n".join(parts))
        parsed = json.loads(raw)
        text = parsed["text"]

        # Extract reference number from the report
        ref = ""
        for line in text.split("\n"):
            if "SCR-" in line:
                start = line.index("SCR-")
                ref = line[start:].split("]")[0].split("*")[0].split("`")[0].strip()
                break

        return ReportResult(
            report_type=report_type,
            markdown=text,
            reference_number=ref,
            input_tokens=parsed.get("input_tokens", 0),
            output_tokens=parsed.get("output_tokens", 0),
        )


def generate_no_match_report(entity_data: dict, l1_result: dict) -> str:
    """Generate a simple no-match report without LLM (pure template)."""
    from datetime import datetime, timezone

    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%Y-%m-%d %H:%M:%S UTC")
    ref = f"SCR-{date_str}-0001"

    name = entity_data.get("name", "Unknown")
    entity_type = entity_data.get("entity_type", "Individual")
    dob = entity_data.get("date_of_birth", "N/A")
    nationality = entity_data.get("nationality", "N/A")
    country = entity_data.get("country", "N/A")
    top_score = l1_result.get("top_score", 0)

    return f"""# SANCTIONS / PEP SCREENING REPORT

## Report Details
- **Reference Number**: {ref}
- **Date of Screening**: {date_str}
- **Screening Analyst**: AI-Assisted Screening Tool
- **Report Status**: FINAL

---

## Subject Details
- **Entity Type**: {entity_type}
- **Full Name**: {name}
- **Date of Birth / Incorporation**: {dob}
- **Nationality / Jurisdiction**: {nationality}
- **Country / Region**: {country}

---

## Screening Methodology
- **Database Used**: OpenSanctions (default dataset - ~2.1M entities)
- **Datasets Covered**: Consolidated sanctions, PEPs, regulatory watchlists, debarment lists, criminal records
- **Sanctions Programmes Checked**: OFAC, EU, UK HMT, UN
- **Screening Date/Time**: {time_str}
- **API Match Threshold**: 0.50

---

## Screening Result

**RESULT: NO MATCH**

No matches were identified against any sanctions, PEP, or watchlist databases for the subject.
Highest score returned: {top_score:.2f}

### Match Summary
| Database | Results | Highest Score |
|---|---|---|
| Sanctions | No matches | N/A |
| PEPs | No matches | N/A |
| Watchlists | No matches | N/A |

---

## Recommendation
Based on the screening conducted, no sanctions, PEP, or watchlist concerns have been identified. The subject may proceed through the standard onboarding / review process subject to other applicable due diligence requirements.

---

## Disclaimer
This screening was conducted using publicly available data via the OpenSanctions API. This report does not constitute legal advice. The screening covers major international sanctions programmes but may not include all local or sector-specific lists.
"""
