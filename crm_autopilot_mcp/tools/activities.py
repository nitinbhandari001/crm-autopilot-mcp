"""MCP tools for logging CRM activities."""
from __future__ import annotations
from mcp.server.fastmcp import FastMCP
from . import get_services
from ..exceptions import HubSpotAPIError


async def _log_activity(contact_id: str, activity_type: str, body: str) -> str:
    svc = get_services()
    try:
        log = await svc.hubspot.create_engagement(contact_id, activity_type, body)
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    return f"Logged {activity_type} (id={log.id}) on contact {contact_id}."


async def _get_recent_activities(contact_id: str, limit: int = 10) -> str:
    svc = get_services()
    try:
        activities = await svc.hubspot.get_recent_activities(contact_id, limit)
    except HubSpotAPIError as e:
        return f"HubSpot error: {e}"
    if not activities:
        return f"No recent activities for contact {contact_id!r}."
    lines = [f"Recent activities for contact {contact_id}:"]
    for a in activities:
        lines.append(f"  [{a.id}] {a.type} — {a.timestamp or '(no timestamp)'}")
    return "\n".join(lines)


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def log_activity(contact_id: str, activity_type: str, body: str) -> str:
        """Log an activity (note/email/call) on a contact.

        activity_type: one of note, email, call
        """
        return await _log_activity(contact_id, activity_type, body)

    @mcp.tool()
    async def get_recent_activities(contact_id: str, limit: int = 10) -> str:
        """Get recent activities for a contact."""
        return await _get_recent_activities(contact_id, limit)
