"""OpenSanctions API client — supports both hosted and self-hosted (yente)."""

import logging
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class OpenSanctionsClient:
    """Client for the OpenSanctions / yente match API."""

    def __init__(self):
        self.base_url = settings.opensanctions_api_url.rstrip("/")
        self.api_key = settings.opensanctions_api_key

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"ApiKey {self.api_key}"
        return headers

    async def match(
        self,
        schema: str,
        properties: dict[str, list[str]],
        dataset: str = "default",
    ) -> dict[str, Any]:
        """Match an entity against the OpenSanctions database.

        Args:
            schema: Entity schema (Person, Company, Vessel)
            properties: Entity properties in OpenSanctions format
            dataset: Dataset to search (default, sanctions, peps, etc.)
        """
        url = f"{self.base_url}/match/{dataset}"
        payload = {
            "queries": {
                "subject": {
                    "schema": schema,
                    "properties": properties,
                }
            }
        }

        logger.info("OpenSanctions match: schema=%s, dataset=%s", schema, dataset)

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload, headers=self._headers())
            resp.raise_for_status()
            return resp.json()

    async def health(self) -> bool:
        """Check if the OpenSanctions API is reachable."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/healthz")
                return resp.status_code == 200
        except httpx.HTTPError:
            return False
