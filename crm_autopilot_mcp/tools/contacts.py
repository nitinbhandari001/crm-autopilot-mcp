"""MCP tools for HubSpot contact operations."""
from __future__ import annotations
from mcp.server.fastmcp import FastMCP
from . import get_services
from ..exceptions import ContactNotFoundError, HubSpotAPIError


async def _get_contact(contact_id: str) -> str:
    svc = get_services()
    try:
        c = await svc.hubspot.get_contact(contact_id)
    except ContactNotFoundError:
        return f"Contact {contact_id!r} not found."
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    lines = [
        f"ID: {c.id}",
        f"Name: {c.full_name}",
        f"Email: {c.email or '—'}",
        f"Company: {c.company or '—'}",
        f"Phone: {c.phone or '—'}",
        f"Stage: {c.lifecycle_stage or '—'}",
        f"Lead status: {c.lead_status or '—'}",
    ]
    return "\n".join(lines)


async def _find_contact(email: str) -> str:
    svc = get_services()
    try:
        c = await svc.hubspot.get_contact_by_email(email)
    except ContactNotFoundError:
        return f"No contact found with email {email!r}."
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    return await _get_contact(c.id)


async def _search_contacts(query: str, limit: int = 10) -> str:
    svc = get_services()
    try:
        results = await svc.hubspot.search_contacts(query, limit)
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    if not results:
        return f"No contacts found for {query!r}."
    lines = [f"Found {len(results)} contact(s):"]
    for c in results:
        lines.append(f"  [{c.id}] {c.full_name} — {c.email or '(no email)'} — {c.company or ''}")
    return "\n".join(lines)


async def _update_contact(contact_id: str, properties: dict[str, str]) -> str:
    svc = get_services()
    try:
        c = await svc.hubspot.update_contact(contact_id, properties)
    except ContactNotFoundError:
        return f"Contact {contact_id!r} not found."
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    updated = ", ".join(f"{k}={v!r}" for k, v in properties.items())
    return f"Updated contact {c.id} ({c.full_name}): {updated}"


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def get_contact(contact_id: str) -> str:
        """Retrieve a contact by HubSpot ID."""
        return await _get_contact(contact_id)

    @mcp.tool()
    async def find_contact_by_email(email: str) -> str:
        """Look up a contact by email address."""
        return await _find_contact(email)

    @mcp.tool()
    async def search_contacts(query: str, limit: int = 10) -> str:
        """Search contacts by name, email, or company."""
        return await _search_contacts(query, limit)

    @mcp.tool()
    async def update_contact(contact_id: str, properties: dict[str, str]) -> str:
        """Update properties on a contact. properties is a dict of field→value."""
        return await _update_contact(contact_id, properties)
