"""Service layer — factory and container."""
from __future__ import annotations
from dataclasses import dataclass
import httpx
from ..config import Settings
from .hubspot import HubSpotService
from .ai import AIService


@dataclass
class ServiceContainer:
    hubspot: HubSpotService
    ai: AIService
    _http_client: httpx.AsyncClient

    async def close(self) -> None:
        await self._http_client.aclose()


async def create_services(settings: Settings) -> ServiceContainer:
    client = httpx.AsyncClient(timeout=30.0)
    hubspot = HubSpotService(
        access_token=settings.hubspot_access_token,
        client=client,
    )
    ai = AIService.from_settings(settings)
    return ServiceContainer(hubspot=hubspot, ai=ai, _http_client=client)
