"""L1 Screening Agent — screens entities against OpenSanctions.

Optimised flow:
1. Call OpenSanctions API directly (no LLM needed)
2. If no results or all scores < 0.50 → NO_MATCH (skip LLM entirely)
3. Only invoke Claude for ambiguous cases that need classification reasoning
"""

import json
import logging
from dataclasses import dataclass, field
from typing import Any

from app.agents.base import BaseAgent, load_prompt, load_resource
from app.core.config import settings
from app.services.opensanctions import OpenSanctionsClient

logger = logging.getLogger(__name__)

SCORE_TRUE_MATCH = 0.80
SCORE_POTENTIAL_MATCH = 0.50


@dataclass
class L1Result:
    classification: str  # no_match / true_match / potential_match / need_more_info
    top_score: float = 0.0
    matches: list[dict[str, Any]] = field(default_factory=list)
    raw_response: dict[str, Any] = field(default_factory=dict)
    reasoning: str = ""
    input_tokens: int = 0
    output_tokens: int = 0


class L1ScreeningAgent(BaseAgent):
    agent_prompt_file = "l1-screening-agent.md"
    resource_files = ["entity-fields.md", "sanctions-lists.md"]
    model = settings.model_l1

    def __init__(self):
        super().__init__()
        self.os_client = OpenSanctionsClient()

    async def screen(self, entity_type: str, entity_data: dict) -> L1Result:
        """Run L1 screening. Uses direct API call first, LLM only when needed."""
        # Step 1: Build schema mapping
        schema = self._entity_type_to_schema(entity_type)
        properties = self._build_properties(entity_data)

        # Step 2: Call OpenSanctions API directly
        api_response = await self.os_client.match(schema, properties)
        results = self._extract_results(api_response)

        # Step 3: Fast path — clear no match
        if not results or all(r["score"] < SCORE_POTENTIAL_MATCH for r in results):
            return L1Result(
                classification="no_match",
                top_score=results[0]["score"] if results else 0.0,
                matches=results,
                raw_response=api_response,
                reasoning="No results above the 0.50 threshold.",
            )

        # Step 4: Fast path — clear true match (score >= 0.80 AND has confirmed data points)
        top = results[0]
        if top["score"] >= SCORE_TRUE_MATCH and self._has_confirmed_data_points(
            entity_data, top
        ):
            return L1Result(
                classification="true_match",
                top_score=top["score"],
                matches=results,
                raw_response=api_response,
                reasoning=f"Score {top['score']:.2f} with confirmed data points.",
            )

        # Step 5: Ambiguous case — use LLM for nuanced classification
        return await self._classify_with_llm(entity_data, results, api_response)

    async def _classify_with_llm(
        self, entity_data: dict, results: list[dict], api_response: dict
    ) -> L1Result:
        """Use Claude to classify ambiguous results."""
        user_msg = (
            "Classify the following L1 screening results.\n\n"
            f"## Subject Data\n```json\n{json.dumps(entity_data, indent=2)}\n```\n\n"
            f"## API Results\n```json\n{json.dumps(results[:5], indent=2)}\n```\n\n"
            "Respond in JSON format:\n"
            '{"classification": "true_match|potential_match|no_match|need_more_info", '
            '"reasoning": "explanation"}'
        )
        raw = await self.run(user_msg)
        parsed = json.loads(raw)
        text = parsed["text"]

        # Parse LLM response
        try:
            # Extract JSON from the text response
            json_start = text.index("{")
            json_end = text.rindex("}") + 1
            llm_result = json.loads(text[json_start:json_end])
        except (ValueError, json.JSONDecodeError):
            llm_result = {"classification": "potential_match", "reasoning": text}

        return L1Result(
            classification=llm_result.get("classification", "potential_match"),
            top_score=results[0]["score"] if results else 0.0,
            matches=results,
            raw_response=api_response,
            reasoning=llm_result.get("reasoning", ""),
            input_tokens=parsed.get("input_tokens", 0),
            output_tokens=parsed.get("output_tokens", 0),
        )

    @staticmethod
    def _entity_type_to_schema(entity_type: str) -> str:
        return {
            "individual": "Person",
            "organisation": "Company",
            "vessel": "Vessel",
        }.get(entity_type.lower(), "Person")

    @staticmethod
    def _build_properties(entity_data: dict) -> dict[str, list[str]]:
        """Map flat entity_data dict to OpenSanctions properties format."""
        mapping = {
            "name": "name",
            "date_of_birth": "birthDate",
            "nationality": "nationality",
            "country": "country",
            "first_name": "firstName",
            "last_name": "lastName",
            "middle_name": "middleName",
            "gender": "gender",
            "birth_place": "birthPlace",
            "passport_number": "passportNumber",
            "id_number": "idNumber",
            "address": "address",
            "aliases": "alias",
            "registration_number": "registrationNumber",
            "tax_number": "taxNumber",
            "jurisdiction": "jurisdiction",
            "imo_number": "imoNumber",
            "flag": "flag",
            "mmsi": "mmsi",
            "call_sign": "callSign",
            "vessel_type": "type",
            "tonnage": "tonnage",
        }
        props: dict[str, list[str]] = {}
        for key, api_prop in mapping.items():
            val = entity_data.get(key)
            if val is None:
                continue
            if isinstance(val, list):
                if val:
                    props[api_prop] = [str(v) for v in val]
            else:
                props[api_prop] = [str(val)]
        return props

    @staticmethod
    def _extract_results(api_response: dict) -> list[dict[str, Any]]:
        """Extract and sort match results from the API response."""
        results = []
        responses = api_response.get("responses", {})
        for _query_id, resp in responses.items():
            for r in resp.get("results", []):
                results.append({
                    "id": r.get("id"),
                    "caption": r.get("caption"),
                    "schema": r.get("schema"),
                    "score": r.get("score", 0),
                    "datasets": r.get("datasets", []),
                    "properties": r.get("properties", {}),
                    "match": r.get("match", False),
                })
        results.sort(key=lambda x: x["score"], reverse=True)
        return results

    @staticmethod
    def _has_confirmed_data_points(entity_data: dict, match: dict) -> bool:
        """Check if at least one data point besides name is confirmed."""
        props = match.get("properties", {})
        checks = [
            ("date_of_birth", "birthDate"),
            ("nationality", "nationality"),
            ("id_number", "idNumber"),
            ("passport_number", "passportNumber"),
            ("jurisdiction", "jurisdiction"),
            ("imo_number", "imoNumber"),
        ]
        for entity_key, prop_key in checks:
            entity_val = entity_data.get(entity_key)
            if not entity_val:
                continue
            match_vals = props.get(prop_key, [])
            if any(str(entity_val).lower() in str(v).lower() for v in match_vals):
                return True
        return False
