"""MCP tools for logging CRM activities."""
from typing import Any, Literal
from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register activity tools on the MCP server."""

    @mcp.tool()
    def log_call(
        contact_id: str,
        duration_seconds: int,
        notes: str,
        outcome: Literal["CONNECTED", "LEFT_VOICEMAIL", "NO_ANSWER"] = "CONNECTED",
    ) -> dict[str, Any]:
        """Log a phone call activity on a contact.

        Args:
            contact_id: HubSpot contact ID.
            duration_seconds: Call duration.
            notes: Call notes/summary.
            outcome: Call disposition.

        Returns:
            Created engagement record.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def log_email(
        contact_id: str,
        subject: str,
        body: str,
        direction: Literal["INBOUND", "OUTBOUND"] = "OUTBOUND",
    ) -> dict[str, Any]:
        """Log an email activity on a contact.

        Args:
            contact_id: HubSpot contact ID.
            subject: Email subject line.
            body: Email body text.
            direction: Whether sent or received.

        Returns:
            Created engagement record.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def add_note(contact_id: str, note: str) -> dict[str, Any]:
        """Add a note to a contact.

        Args:
            contact_id: HubSpot contact ID.
            note: Note body text.

        Returns:
            Created note record.
        """
        raise NotImplementedError("TODO")
