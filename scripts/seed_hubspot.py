"""Seed HubSpot with 50 fake contacts for development. Idempotent by email."""
from __future__ import annotations
import asyncio
import os
import sys
from pathlib import Path

# allow running from project root without install
sys.path.insert(0, str(Path(__file__).parent.parent))

import httpx
import structlog
from dotenv import load_dotenv
from faker import Faker

load_dotenv()
log = structlog.get_logger(__name__)
fake = Faker()

BASE_URL = "https://api.hubapi.com"
STAGES = ["lead", "marketingqualifiedlead", "salesqualifiedlead", "opportunity", "customer"]


async def _upsert_contact(client: httpx.AsyncClient, token: str, props: dict) -> str | None:
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # search first (idempotent)
    search = await client.post(
        f"{BASE_URL}/crm/v3/objects/contacts/search",
        headers=headers,
        json={
            "filterGroups": [
                {"filters": [{"propertyName": "email", "operator": "EQ", "value": props["email"]}]}
            ],
            "limit": 1,
        },
    )
    results = search.json().get("results", [])
    if results:
        log.info("contact_exists", email=props["email"], id=results[0]["id"])
        return results[0]["id"]

    r = await client.post(
        f"{BASE_URL}/crm/v3/objects/contacts",
        headers=headers,
        json={"properties": props},
    )
    if r.is_success:
        cid = r.json()["id"]
        log.info("contact_created", email=props["email"], id=cid)
        return cid
    log.warning("contact_failed", email=props["email"], status=r.status_code, body=r.text[:120])
    return None


async def main(count: int = 50) -> None:
    token = os.getenv("HUBSPOT_ACCESS_TOKEN", "")
    if not token:
        log.error("HUBSPOT_ACCESS_TOKEN not set — aborting")
        return

    structlog.configure(
        processors=[structlog.stdlib.add_log_level, structlog.dev.ConsoleRenderer()]
    )

    async with httpx.AsyncClient(timeout=30.0) as client:
        created = 0
        for i in range(count):
            props = {
                "email": fake.unique.email(),
                "firstname": fake.first_name(),
                "lastname": fake.last_name(),
                "company": fake.company(),
                "phone": fake.phone_number()[:20],
                "lifecyclestage": fake.random_element(STAGES),
            }
            cid = await _upsert_contact(client, token, props)
            if cid:
                created += 1
            # stay well under rate limits
            await asyncio.sleep(0.1)

    log.info("seed_complete", requested=count, created=created)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=50)
    args = parser.parse_args()
    asyncio.run(main(args.count))
