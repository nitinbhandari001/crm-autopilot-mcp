"""MCP tools for HubSpot deal operations."""
from typing import Any
from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register deal tools on the MCP server."""

    @mcp.tool()
    def create_deal(
        deal_name: str,
        amount: float | None = None,
        stage: str = "appointmentscheduled",
        contact_id: str | None = None,
    ) -> dict[str, Any]:
        """Create a new deal in HubSpot.

        Args:
            deal_name: Name of the deal.
            amount: Deal value in USD.
            stage: Pipeline stage ID.
            contact_id: Associate with a contact.

        Returns:
            Created deal record.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def update_deal_stage(deal_id: str, stage: str) -> dict[str, Any]:
        """Move a deal to a new pipeline stage.

        Args:
            deal_id: HubSpot deal ID.
            stage: Target stage ID.

        Returns:
            Updated deal record.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def get_deal(deal_id: str) -> dict[str, Any]:
        """Retrieve a deal by ID.

        Args:
            deal_id: HubSpot deal ID.

        Returns:
            Deal record.
        """
        raise NotImplementedError("TODO")
