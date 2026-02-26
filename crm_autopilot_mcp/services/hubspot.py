"""HubSpot v3 API service."""
from __future__ import annotations
import asyncio
from typing import Any
import httpx
import structlog
from ..config import Settings
from ..exceptions import (
    ContactNotFoundError,
    DealNotFoundError,
    HubSpotAPIError,
    RateLimitError,
)
from ..models import ActivityLog, ContactInfo, DealInfo

log = structlog.get_logger(__name__)

_PROPS_CONTACT = "email,firstname,lastname,company,phone,lifecyclestage,hs_lead_status"
_PROPS_DEAL = "dealname,amount,dealstage,closedate"


class HubSpotService:
    BASE_URL = "https://api.hubapi.com"

    def __init__(
        self,
        access_token: str,
        client: httpx.AsyncClient,
        max_retries: int = 3,
    ) -> None:
        self._token = access_token
        self._client = client
        self._max_retries = max_retries
        self._sem = asyncio.Semaphore(10)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        url = f"{self.BASE_URL}{path}"
        headers = {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        }
        delay = 1.0
        async with self._sem:
            for attempt in range(self._max_retries):
                try:
                    r = await self._client.request(
                        method, url, headers=headers, **kwargs
                    )
                except httpx.RequestError as exc:
                    raise HubSpotAPIError(0, str(exc)) from exc

                if r.status_code == 429:
                    retry_after = int(r.headers.get("Retry-After", delay))
                    log.warning("rate_limit", retry_after=retry_after, attempt=attempt)
                    if attempt < self._max_retries - 1:
                        await asyncio.sleep(retry_after)
                        delay *= 2
                        continue
                    raise RateLimitError(retry_after)

                if r.status_code == 404:
                    return {}  # callers handle empty dict as not found

                if not r.is_success:
                    body = r.text[:200]
                    raise HubSpotAPIError(r.status_code, body)

                return r.json()

        raise HubSpotAPIError(0, "Max retries exhausted")

    @staticmethod
    def _parse_contact(data: dict[str, Any]) -> ContactInfo:
        p = data.get("properties", {})
        return ContactInfo(
            id=data["id"],
            email=p.get("email"),
            first_name=p.get("firstname"),
            last_name=p.get("lastname"),
            company=p.get("company"),
            phone=p.get("phone"),
            lifecycle_stage=p.get("lifecyclestage"),
            lead_status=p.get("hs_lead_status"),
        )

    @staticmethod
    def _parse_deal(data: dict[str, Any]) -> DealInfo:
        p = data.get("properties", {})
        amount = p.get("amount")
        return DealInfo(
            id=data["id"],
            name=p.get("dealname"),
            amount=float(amount) if amount else None,
            stage=p.get("dealstage"),
            close_date=p.get("closedate"),
        )

    # ------------------------------------------------------------------
    # Contacts
    # ------------------------------------------------------------------

    async def get_contact(self, contact_id: str) -> ContactInfo:
        data = await self._request(
            "GET",
            f"/crm/v3/objects/contacts/{contact_id}",
            params={"properties": _PROPS_CONTACT},
        )
        if not data:
            raise ContactNotFoundError(contact_id)
        return self._parse_contact(data)

    async def get_contact_by_email(self, email: str) -> ContactInfo:
        payload = {
            "filterGroups": [
                {"filters": [{"propertyName": "email", "operator": "EQ", "value": email}]}
            ],
            "properties": _PROPS_CONTACT.split(","),
            "limit": 1,
        }
        data = await self._request("POST", "/crm/v3/objects/contacts/search", json=payload)
        results = data.get("results", [])
        if not results:
            raise ContactNotFoundError(email)
        return self._parse_contact(results[0])

    async def search_contacts(self, query: str, limit: int = 10) -> list[ContactInfo]:
        payload = {
            "query": query,
            "properties": _PROPS_CONTACT.split(","),
            "limit": min(limit, 100),
        }
        data = await self._request("POST", "/crm/v3/objects/contacts/search", json=payload)
        return [self._parse_contact(r) for r in data.get("results", [])]

    async def update_contact(self, contact_id: str, properties: dict[str, str]) -> ContactInfo:
        await self._request(
            "PATCH",
            f"/crm/v3/objects/contacts/{contact_id}",
            json={"properties": properties},
        )
        return await self.get_contact(contact_id)

    # ------------------------------------------------------------------
    # Deals
    # ------------------------------------------------------------------

    async def get_deals(self, contact_id: str) -> list[DealInfo]:
        data = await self._request(
            "GET",
            f"/crm/v3/objects/contacts/{contact_id}/associations/deals",
        )
        deal_ids = [r["id"] for r in data.get("results", [])]
        deals = []
        for did in deal_ids[:20]:
            d = await self._request(
                "GET",
                f"/crm/v3/objects/deals/{did}",
                params={"properties": _PROPS_DEAL},
            )
            if d:
                deal = self._parse_deal(d)
                deals.append(DealInfo(
                    id=deal.id,
                    name=deal.name,
                    amount=deal.amount,
                    stage=deal.stage,
                    close_date=deal.close_date,
                    contact_id=contact_id,
                ))
        return deals

    async def get_deal(self, deal_id: str) -> DealInfo:
        data = await self._request(
            "GET",
            f"/crm/v3/objects/deals/{deal_id}",
            params={"properties": _PROPS_DEAL},
        )
        if not data:
            raise DealNotFoundError(deal_id)
        return self._parse_deal(data)

    # ------------------------------------------------------------------
    # Engagements / Activities
    # ------------------------------------------------------------------

    async def create_engagement(
        self,
        contact_id: str,
        activity_type: str,
        body: str,
    ) -> ActivityLog:
        object_type = activity_type.lower()
        if object_type not in ("note", "email", "call", "task"):
            object_type = "note"
        payload: dict[str, Any] = {
            "properties": {
                "hs_note_body" if object_type == "note" else "hs_email_text": body,
            },
            "associations": [
                {
                    "to": {"id": contact_id},
                    "types": [
                        {
                            "associationCategory": "HUBSPOT_DEFINED",
                            "associationTypeId": 1,
                        }
                    ],
                }
            ],
        }
        data = await self._request(
            "POST", f"/crm/v3/objects/{object_type}s", json=payload
        )
        return ActivityLog(
            id=data.get("id", "unknown"),
            type=activity_type,
            body=body,
            contact_id=contact_id,
        )

    async def get_recent_activities(
        self, contact_id: str, limit: int = 10
    ) -> list[ActivityLog]:
        activities: list[ActivityLog] = []
        for obj_type in ("notes", "emails", "calls"):
            data = await self._request(
                "GET",
                f"/crm/v3/objects/contacts/{contact_id}/associations/{obj_type}",
            )
            for item in data.get("results", [])[:limit]:
                activities.append(
                    ActivityLog(
                        id=item["id"],
                        type=obj_type.rstrip("s"),
                        contact_id=contact_id,
                    )
                )
        return activities[:limit]
