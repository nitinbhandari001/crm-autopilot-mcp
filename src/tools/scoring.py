"""MCP tools for AI-powered lead scoring."""
from typing import Any
from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register scoring tools on the MCP server."""

    @mcp.tool()
    def score_lead(contact_id: str) -> dict[str, Any]:
        """Score a lead 0-100 using AI analysis of CRM data.

        Args:
            contact_id: HubSpot contact ID to score.

        Returns:
            Dict with keys: score (int), tier (str), reasoning (str).
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def bulk_score_leads(contact_ids: list[str]) -> list[dict[str, Any]]:
        """Score multiple leads in batch.

        Args:
            contact_ids: List of HubSpot contact IDs.

        Returns:
            List of score results, same order as input.
        """
        raise NotImplementedError("TODO")
