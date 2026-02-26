"""FastMCP server entry point for CRM Autopilot."""
from mcp.server.fastmcp import FastMCP
from .config import Config
from .tools import contacts, deals, activities, scoring

mcp = FastMCP("crm-autopilot-mcp")

# Register tools
contacts.register(mcp)
deals.register(mcp)
activities.register(mcp)
scoring.register(mcp)


def main() -> None:
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
