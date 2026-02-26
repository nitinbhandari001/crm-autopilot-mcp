# crm-autopilot-mcp

MCP server exposing HubSpot CRM operations to Claude AI.

## Status: Implemented

## Stack
- Python 3.12+
- FastMCP (mcp>=1.26) + lifespan context manager
- httpx (async), pydantic v2, openai SDK, structlog, python-dotenv

## Package Layout
```
crm_autopilot_mcp/
  server.py          # FastMCP entry point + lifespan
  config.py          # Settings frozen dataclass, get_settings() singleton
  exceptions.py      # CRMAutoError hierarchy
  models.py          # Pydantic v2 frozen models
  tools/
    __init__.py      # get_services() / set_services()
    contacts.py      # get_contact, find_contact_by_email, search_contacts, update_contact
    deals.py         # get_contact_deals, get_deal
    activities.py    # log_activity, get_recent_activities
    scoring.py       # score_lead, generate_follow_up, summarize_contact
  services/
    __init__.py      # ServiceContainer + create_services() async factory
    hubspot.py       # HubSpotService — semaphore + retry, v3 API
    ai.py            # AIService — Groq→Gemini→OpenRouter→heuristic fallback
```

## Commands
```bash
# activate venv
.venv\Scripts\activate

# run server
python -m crm_autopilot_mcp.server

# run tests
pytest tests/ -v

# seed dev data
python scripts/seed_hubspot.py --count 50
```

## Conventions
- All tools `async def` at module level, wrapped by `register(mcp)`
- Tools return formatted text strings (not dicts)
- AI calls via `asyncio.to_thread()` (sync OpenAI SDK)
- Exceptions mapped to user-friendly strings in tool layer
- Rate limit: `Semaphore(10)` + exponential backoff on 429
