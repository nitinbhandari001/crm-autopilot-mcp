"""MCP tools for AI-powered lead scoring and follow-up."""
from __future__ import annotations
import asyncio
from mcp.server.fastmcp import FastMCP
from . import get_services
from ..exceptions import ContactNotFoundError, HubSpotAPIError


async def _score_lead(contact_id: str) -> str:
    svc = get_services()
    try:
        contact = await svc.hubspot.get_contact(contact_id)
        deals = await svc.hubspot.get_deals(contact_id)
    except ContactNotFoundError:
        return f"Contact {contact_id!r} not found."
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    result = await asyncio.to_thread(svc.ai.score_lead, contact, deals)
    return (
        f"Lead score for {contact.full_name} [{contact_id}]:\n"
        f"  Score: {result.score}/100\n"
        f"  Tier: {result.tier}\n"
        f"  Reasoning: {result.reasoning}\n"
        f"  Provider: {result.provider}"
    )


async def _generate_follow_up(contact_id: str, context: str = "") -> str:
    svc = get_services()
    try:
        contact = await svc.hubspot.get_contact(contact_id)
    except ContactNotFoundError:
        return f"Contact {contact_id!r} not found."
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    draft = await asyncio.to_thread(svc.ai.generate_follow_up, contact, context)
    return (
        f"Follow-up draft for {contact.full_name}:\n"
        f"Subject: {draft.subject}\n\n"
        f"{draft.body}\n\n"
        f"[Provider: {draft.provider}]"
    )


async def _summarize_contact(contact_id: str) -> str:
    svc = get_services()
    try:
        contact = await svc.hubspot.get_contact(contact_id)
        deals = await svc.hubspot.get_deals(contact_id)
    except ContactNotFoundError:
        return f"Contact {contact_id!r} not found."
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    summary = await asyncio.to_thread(svc.ai.summarize_contact, contact, deals)
    return f"Summary for {contact.full_name}:\n{summary}"


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def score_lead(contact_id: str) -> str:
        """Score a lead 0-100 with tier (A/B/C) using AI + heuristic fallback."""
        return await _score_lead(contact_id)

    @mcp.tool()
    async def generate_follow_up(contact_id: str, context: str = "") -> str:
        """Generate a personalized follow-up email draft for a contact."""
        return await _generate_follow_up(contact_id, context)

    @mcp.tool()
    async def summarize_contact(contact_id: str) -> str:
        """Generate a concise AI summary of a contact and their deals."""
        return await _summarize_contact(contact_id)
