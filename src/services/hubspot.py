"""HubSpot API client wrapper."""
from typing import Any
import httpx
from ..config import Config


class HubSpotClient:
    """Thin wrapper around HubSpot v3 API."""

    BASE_URL = "https://api.hubapi.com"

    def __init__(self, config: Config) -> None:
        """Initialise with config.

        Args:
            config: App config with access token.
        """
        self.config = config
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "HubSpotClient":
        """Open HTTP session."""
        raise NotImplementedError("TODO")

    async def __aexit__(self, *args: Any) -> None:
        """Close HTTP session."""
        raise NotImplementedError("TODO")

    async def create_contact(self, properties: dict[str, Any]) -> dict[str, Any]:
        """POST /crm/v3/objects/contacts."""
        raise NotImplementedError("TODO")

    async def search_contacts(self, query: str, limit: int) -> list[dict[str, Any]]:
        """POST /crm/v3/objects/contacts/search."""
        raise NotImplementedError("TODO")

    async def update_contact(self, contact_id: str, properties: dict[str, Any]) -> dict[str, Any]:
        """PATCH /crm/v3/objects/contacts/{id}."""
        raise NotImplementedError("TODO")

    async def create_deal(self, properties: dict[str, Any]) -> dict[str, Any]:
        """POST /crm/v3/objects/deals."""
        raise NotImplementedError("TODO")

    async def create_engagement(self, engagement_type: str, metadata: dict[str, Any]) -> dict[str, Any]:
        """POST /engagements/v1/engagements."""
        raise NotImplementedError("TODO")
