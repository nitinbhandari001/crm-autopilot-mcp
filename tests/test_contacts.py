"""Tests for contact MCP tools."""
from __future__ import annotations
import pytest
from unittest.mock import AsyncMock
from crm_autopilot_mcp.exceptions import ContactNotFoundError
from crm_autopilot_mcp.tools.contacts import (
    _get_contact,
    _find_contact,
    _search_contacts,
    _update_contact,
)
from crm_autopilot_mcp.tools import get_services


@pytest.mark.asyncio
async def test_get_contact_success(sample_contact):
    result = await _get_contact("123")
    assert "Alice Smith" in result
    assert "alice@example.com" in result
    assert "Acme Corp" in result


@pytest.mark.asyncio
async def test_get_contact_not_found():
    svc = get_services()
    svc.hubspot.get_contact.side_effect = ContactNotFoundError("999")
    result = await _get_contact("999")
    assert "not found" in result.lower()
    svc.hubspot.get_contact.side_effect = None


@pytest.mark.asyncio
async def test_search_returns_results(sample_contact):
    result = await _search_contacts("alice")
    assert "Found 1 contact(s)" in result
    assert "Alice Smith" in result
    assert "alice@example.com" in result


@pytest.mark.asyncio
async def test_search_empty():
    svc = get_services()
    svc.hubspot.search_contacts.return_value = []
    result = await _search_contacts("nobody")
    assert "No contacts found" in result


@pytest.mark.asyncio
async def test_update_success(sample_contact):
    result = await _update_contact("123", {"lifecyclestage": "opportunity"})
    assert "Updated contact" in result
    assert "123" in result
