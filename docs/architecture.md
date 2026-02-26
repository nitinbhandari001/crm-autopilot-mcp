# Architecture — crm-autopilot-mcp

## Overview

MCP server that exposes HubSpot CRM operations as tools callable by Claude.

## Component Diagram

```
Claude (MCP client)
       │
       │ MCP protocol (stdio / SSE)
       ▼
 FastMCP Server (server.py)
       │
  ┌────┴────┐
  │  Tools  │  contacts | deals | activities | scoring
  └────┬────┘
       │
  ┌────┴────────┐
  │  Services   │
  │  hubspot.py │──► HubSpot v3 API
  │  ai.py      │──► Anthropic Claude API
  └─────────────┘
```

## Data Flow

1. Claude sends tool call (e.g., `create_contact`)
2. FastMCP routes to `tools/contacts.py::create_contact`
3. Tool validates inputs, calls `HubSpotClient`
4. `HubSpotClient` makes HTTPS request to HubSpot API
5. Response mapped to clean dict, returned to Claude

## Key Design Decisions

- **Async-first**: All HubSpot calls use `httpx.AsyncClient`
- **No ORM**: Raw API calls for simplicity + portability
- **Tool granularity**: One `@mcp.tool()` per CRM operation

## TODO
- [ ] Implement all tool bodies
- [ ] Add retry logic with exponential backoff
- [ ] Add rate limiting (HubSpot: 110 req/10s)
- [ ] Add request/response logging via structlog
