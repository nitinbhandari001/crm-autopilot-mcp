# crm-autopilot-mcp

MCP server exposing HubSpot CRM operations to Claude AI.

## Stack
- Python 3.10+
- FastMCP (mcp>=1.26)
- HubSpot API Client
- httpx, structlog, python-dotenv

## Architecture
```
src/
  server.py          # FastMCP server entry point
  config.py          # Settings from env vars
  tools/
    contacts.py      # MCP tools: create/search/update contacts
    deals.py         # MCP tools: create/update deals
    activities.py    # MCP tools: log calls, emails, notes
    scoring.py       # MCP tools: score leads with AI
  services/
    hubspot.py       # HubSpot API wrapper
    ai.py            # Anthropic client helpers
```

## Key Files
- `src/server.py` — FastMCP app, registers all tools
- `src/config.py` — Config dataclass, loads .env
- `src/services/hubspot.py` — All raw HubSpot API calls

## Conventions
- All tools decorated with `@mcp.tool()`
- Return dicts, not raw API objects
- Use structlog for logging
- Raise `ValueError` for bad inputs, `RuntimeError` for API errors

## Commands
```bash
# Activate venv
.venv\Scripts\activate

# Run MCP server
python -m crm_autopilot_mcp.server

# Run tests
pytest tests/
```

## Status
Scaffold only — all methods raise NotImplementedError.
