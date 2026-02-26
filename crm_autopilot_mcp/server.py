"""FastMCP server entry point for CRM Autopilot."""
from __future__ import annotations
from contextlib import asynccontextmanager
from typing import AsyncIterator
from mcp.server.fastmcp import FastMCP
from .config import configure_logging, get_settings
from .services import create_services
from .tools import set_services
from .tools import contacts, deals, activities, scoring


@asynccontextmanager
async def lifespan(server: FastMCP) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    container = await create_services(settings)
    set_services(container)
    try:
        yield
    finally:
        await container.close()


mcp = FastMCP("crm-autopilot-mcp", lifespan=lifespan)

contacts.register(mcp)
deals.register(mcp)
activities.register(mcp)
scoring.register(mcp)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
