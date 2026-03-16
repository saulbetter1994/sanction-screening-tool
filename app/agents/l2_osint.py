"""L2 OSINT Agent — conducts open-source intelligence investigation.

Uses Claude with tool_use to perform web searches and evaluate results.
This is the most complex agent requiring the strongest model.
"""

import json
import logging
from dataclasses import dataclass, field
from typing import Any

from app.agents.base import BaseAgent
from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class L2Result:
    determination: str  # confirmed / false_positive / escalate
    reasoning: str = ""
    identity_verification: dict[str, Any] = field(default_factory=dict)
    adverse_media: list[dict[str, Any]] = field(default_factory=list)
    pep_findings: dict[str, Any] = field(default_factory=dict)
    network_analysis: dict[str, Any] = field(default_factory=dict)
    red_flags: list[dict[str, Any]] = field(default_factory=list)
    evidence_log: list[dict[str, Any]] = field(default_factory=list)
    search_queries: list[str] = field(default_factory=list)
    full_text: str = ""
    input_tokens: int = 0
    output_tokens: int = 0


class L2OsintAgent(BaseAgent):
    agent_prompt_file = "l2-osint-agent.md"
    resource_files = [
        "osint-sources.md",
        "pep-definitions.md",
        "red-flags.md",
    ]
    model = settings.model_l2

    def __init__(self, web_search_fn=None):
        super().__init__()
        self._web_search = web_search_fn

    def get_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "web_search",
                "description": (
                    "Search the web for information about an entity. "
                    "Use this to find adverse media, verify identity, check PEP status, etc."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query to execute",
                        }
                    },
                    "required": ["query"],
                },
            },
        ]

    async def investigate(
        self, entity_data: dict, l1_result: dict
    ) -> L2Result:
        """Run L2 OSINT investigation on an entity with L1 match results."""
        user_msg = (
            "Investigate the following entity that received a match in L1 screening.\n\n"
            f"## Subject Data\n```json\n{json.dumps(entity_data, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## L1 Match Results\n```json\n{json.dumps(l1_result, indent=2, ensure_ascii=False)}\n```\n\n"
            "Conduct your investigation following the framework in your instructions. "
            "Use the web_search tool to search for information. "
            "After completing your investigation, provide your findings and determination.\n\n"
            "At the end, output a JSON block with your structured findings:\n"
            "```json\n"
            '{"determination": "confirmed|false_positive|escalate", '
            '"reasoning": "...", '
            '"red_flags": [{"flag": "...", "severity": "high|medium|low", "evidence": "..."}], '
            '"pep_status": "confirmed_pep|rca|no_pep", '
            '"adverse_media_count": 0, '
            '"identity_verified": true|false|null}\n'
            "```"
        )

        async def handle_tools(name: str, input_data: dict) -> Any:
            if name == "web_search" and self._web_search:
                return await self._web_search(input_data["query"])
            return {"error": f"Unknown tool: {name}"}

        raw = await self.run(user_msg, tools_handler=handle_tools)
        parsed = json.loads(raw)
        text = parsed["text"]

        # Parse structured findings from the response
        result = L2Result(
            determination="escalate",
            full_text=text,
            input_tokens=parsed.get("input_tokens", 0),
            output_tokens=parsed.get("output_tokens", 0),
        )

        try:
            json_start = text.rindex("```json")
            json_end = text.rindex("```", json_start + 7)
            findings = json.loads(text[json_start + 7 : json_end].strip())
            result.determination = findings.get("determination", "escalate")
            result.reasoning = findings.get("reasoning", "")
            result.red_flags = findings.get("red_flags", [])
            result.pep_findings = {"status": findings.get("pep_status", "unknown")}
            result.adverse_media = [
                {"count": findings.get("adverse_media_count", 0)}
            ]
            result.identity_verification = {
                "verified": findings.get("identity_verified")
            }
        except (ValueError, json.JSONDecodeError):
            # If structured parsing fails, try to extract determination from text
            text_lower = text.lower()
            if "confirmed true match" in text_lower:
                result.determination = "confirmed"
            elif "false positive" in text_lower:
                result.determination = "false_positive"
            else:
                result.determination = "escalate"
            result.reasoning = text[:500]

        return result
