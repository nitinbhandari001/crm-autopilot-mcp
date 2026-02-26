# Architecture — crm-autopilot-mcp

## Overview

Production MCP server exposing HubSpot CRM operations as tools callable by Claude. Multi-provider AI fallback (Groq → Gemini → OpenRouter → heuristic rules) means zero-key deployments still work.

## Component Diagram

```mermaid
flowchart TD
    Claude["Claude (MCP client)"]
    MCP["FastMCP Server\nserver.py\nlifespan context manager"]
    Tools["Tools Layer\ncontacts | deals | activities | scoring"]
    Services["Services Layer"]
    HS["HubSpotService\nhubspot.py"]
    AI["AIService\nai.py"]
    HSAPI["HubSpot v3 API\napi.hubapi.com"]
    Groq["Groq API"]
    Gemini["Gemini API"]
    OR["OpenRouter API"]
    Heuristic["Heuristic Rules\n(no-key fallback)"]

    Claude -->|"MCP stdio/SSE"| MCP
    MCP --> Tools
    Tools --> Services
    Services --> HS & AI
    HS -->|"httpx.AsyncClient\nSemaphore(10) + retry"| HSAPI
    AI -->|"OpenAI-compat SDK"| Groq
    AI -->|"OpenAI-compat SDK"| Gemini
    AI -->|"OpenAI-compat SDK"| OR
    AI -->|"all providers fail"| Heuristic
```

## Data Flow

1. Claude sends tool call (e.g., `score_lead`)
2. FastMCP routes to `tools/scoring.py::_score_lead`
3. Tool fetches contact + deals from `HubSpotService`
4. `asyncio.to_thread` calls `AIService.score_lead()`
5. AIService tries Groq → Gemini → OpenRouter; falls back to heuristics
6. Returns formatted text string to Claude

## Error Handling

```
HubSpotAPIError (base)
├── ContactNotFoundError  → tool returns "not found" string
├── DealNotFoundError     → tool returns "not found" string
└── RateLimitError        → semaphore + exponential backoff, then raise

AIServiceError            → never raised; heuristic fallback always works
ValidationError           → raised on bad input before any API call
```

## Tool Reference

| Tool | Module | Description |
|------|--------|-------------|
| `get_contact` | contacts | Fetch by HubSpot ID |
| `find_contact_by_email` | contacts | Lookup by email |
| `search_contacts` | contacts | Full-text search |
| `update_contact` | contacts | Patch properties |
| `get_contact_deals` | deals | List associated deals |
| `get_deal` | deals | Fetch deal by ID |
| `log_activity` | activities | Create note/email/call |
| `get_recent_activities` | activities | List recent engagements |
| `score_lead` | scoring | 0-100 score + A/B/C tier |
| `generate_follow_up` | scoring | Personalized email draft |
| `summarize_contact` | scoring | 2-3 sentence summary |

## AI Fallback Chain

```
1. Groq (llama-3.1-8b-instant)    — fastest, free tier
2. Gemini (gemini-2.0-flash)      — Google, generous quota
3. OpenRouter (llama-3.1-8b free) — aggregator fallback
4. Heuristic rules                — always works, no API key needed
```

Configure via `AI_PROVIDER` + `AI_FALLBACK_ENABLED=true` (default).

## Rate Limiting

- `asyncio.Semaphore(10)` — max 10 concurrent HubSpot requests
- Exponential backoff on 429 responses (reads `Retry-After` header)
- Max 3 retries per request

## Key Design Decisions

- **Async-first** — all I/O via `httpx.AsyncClient`; AI calls via `asyncio.to_thread`
- **OpenAI-compat SDK** — one client interface for all AI providers
- **Module-level tool functions** — `_get_contact()` etc. are directly testable without MCP
- **`lifespan` context manager** — clean startup/teardown of HTTP clients
- **Frozen Pydantic models** — immutable domain objects, safe to cache
