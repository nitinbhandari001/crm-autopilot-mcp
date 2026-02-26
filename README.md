# crm-autopilot-mcp

Production MCP server that exposes HubSpot CRM operations as Claude tools. Multi-provider AI fallback (Groq → Gemini → OpenRouter → heuristic rules) means it works even with no API keys configured.

## Features

- **11 MCP tools** — contacts, deals, activities, AI scoring/follow-up/summary
- **HubSpot v3 API** — full async, semaphore + exponential backoff, domain exceptions
- **AI fallback chain** — Groq → Gemini → OpenRouter → heuristic rules (zero-key safe)
- **No-key mode** — heuristic scoring and template follow-ups when no AI keys set
- **Structlog** — structured JSON-ready logging throughout

## Quickstart

```bash
# 1. Clone and enter project
cd crm-autopilot-mcp

# 2. Create venv + install
py -m venv .venv
.venv\Scripts\activate       # Windows
# source .venv/bin/activate  # macOS/Linux
pip install -e ".[dev]"

# 3. Configure env
cp .env.template .env
# Edit .env — add HUBSPOT_ACCESS_TOKEN (required)
# Add at least one AI key for AI features (optional)

# 4. Run server
python -m crm_autopilot_mcp.server

# 5. Run tests
pytest tests/ -v
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `HUBSPOT_ACCESS_TOKEN` | Yes | — | HubSpot private app token |
| `GROQ_API_KEY` | No | — | Groq API key (primary AI provider) |
| `GEMINI_API_KEY` | No | — | Google Gemini API key (fallback) |
| `OPENROUTER_API_KEY` | No | — | OpenRouter key (second fallback) |
| `AI_PROVIDER` | No | `groq` | Preferred provider order start |
| `AI_FALLBACK_ENABLED` | No | `true` | Enable provider cascade |
| `LOG_LEVEL` | No | `INFO` | DEBUG / INFO / WARNING |

## MCP Tools

### Contacts
| Tool | Args | Description |
|------|------|-------------|
| `get_contact` | `contact_id` | Fetch by HubSpot ID |
| `find_contact_by_email` | `email` | Lookup by email |
| `search_contacts` | `query`, `limit=10` | Full-text search |
| `update_contact` | `contact_id`, `properties` | Patch properties dict |

### Deals
| Tool | Args | Description |
|------|------|-------------|
| `get_contact_deals` | `contact_id` | List associated deals |
| `get_deal` | `deal_id` | Fetch deal by ID |

### Activities
| Tool | Args | Description |
|------|------|-------------|
| `log_activity` | `contact_id`, `activity_type`, `body` | Log note/email/call |
| `get_recent_activities` | `contact_id`, `limit=10` | List recent engagements |

### AI Scoring
| Tool | Args | Description |
|------|------|-------------|
| `score_lead` | `contact_id` | 0-100 score + A/B/C tier |
| `generate_follow_up` | `contact_id`, `context=""` | Personalized email draft |
| `summarize_contact` | `contact_id` | 2-3 sentence summary |

## Seed Dev Data

```bash
python scripts/seed_hubspot.py --count 50
```

Creates 50 fake contacts in HubSpot. Idempotent — skips existing emails.

## Architecture

See [docs/architecture.md](docs/architecture.md) for component diagram, error handling flow, and design decisions.

## Add to Claude Desktop

```json
{
  "mcpServers": {
    "crm-autopilot": {
      "command": "python",
      "args": ["-m", "crm_autopilot_mcp.server"],
      "cwd": "/path/to/crm-autopilot-mcp",
      "env": {
        "HUBSPOT_ACCESS_TOKEN": "your-token"
      }
    }
  }
}
```
