"""MCP tools for HubSpot deal operations."""
from __future__ import annotations
from mcp.server.fastmcp import FastMCP
from . import get_services
from ..exceptions import DealNotFoundError, HubSpotAPIError


async def _get_contact_deals(contact_id: str) -> str:
    svc = get_services()
    try:
        deals = await svc.hubspot.get_deals(contact_id)
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    if not deals:
        return f"No deals found for contact {contact_id!r}."
    lines = [f"Found {len(deals)} deal(s) for contact {contact_id}:"]
    for d in deals:
        amount = f"${d.amount:,.0f}" if d.amount else "—"
        lines.append(
            f"  [{d.id}] {d.name or '(unnamed)'} | {d.stage or '—'} | {amount} | closes {d.close_date or '—'}"
        )
    return "\n".join(lines)


async def _get_deal(deal_id: str) -> str:
    svc = get_services()
    try:
        d = await svc.hubspot.get_deal(deal_id)
    except DealNotFoundError:
        return f"Deal {deal_id!r} not found."
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    amount = f"${d.amount:,.0f}" if d.amount else "—"
    lines = [
        f"ID: {d.id}",
        f"Name: {d.name or '—'}",
        f"Amount: {amount}",
        f"Stage: {d.stage or '—'}",
        f"Close date: {d.close_date or '—'}",
    ]
    return "\n".join(lines)


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def get_contact_deals(contact_id: str) -> str:
        """List all deals associated with a contact."""
        return await _get_contact_deals(contact_id)

    @mcp.tool()
    async def get_deal(deal_id: str) -> str:
        """Retrieve a deal by HubSpot ID."""
        return await _get_deal(deal_id)
