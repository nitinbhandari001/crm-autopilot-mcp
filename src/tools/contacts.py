"""MCP tools for HubSpot contact operations."""
from typing import Any
from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register contact tools on the MCP server."""

    @mcp.tool()
    def create_contact(
        email: str,
        first_name: str,
        last_name: str,
        company: str | None = None,
        phone: str | None = None,
    ) -> dict[str, Any]:
        """Create a new contact in HubSpot.

        Args:
            email: Contact email address.
            first_name: First name.
            last_name: Last name.
            company: Optional company name.
            phone: Optional phone number.

        Returns:
            Created contact record with HubSpot ID.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def search_contacts(query: str, limit: int = 10) -> list[dict[str, Any]]:
        """Search contacts by name, email, or company.

        Args:
            query: Search string.
            limit: Max results to return.

        Returns:
            List of matching contact records.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def update_contact(
        contact_id: str,
        properties: dict[str, Any],
    ) -> dict[str, Any]:
        """Update properties on an existing contact.

        Args:
            contact_id: HubSpot contact ID.
            properties: Dict of property name -> new value.

        Returns:
            Updated contact record.
        """
        raise NotImplementedError("TODO")

    @mcp.tool()
    def get_contact(contact_id: str) -> dict[str, Any]:
        """Retrieve a single contact by ID.

        Args:
            contact_id: HubSpot contact ID.

        Returns:
            Contact record.
        """
        raise NotImplementedError("TODO")
