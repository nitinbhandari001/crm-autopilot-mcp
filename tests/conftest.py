"""Shared pytest fixtures."""
from __future__ import annotations
import pytest
from unittest.mock import AsyncMock, MagicMock
from crm_autopilot_mcp.config import Settings
from crm_autopilot_mcp.models import ContactInfo, DealInfo, FollowUpDraft, LeadScore
from crm_autopilot_mcp.services import ServiceContainer
from crm_autopilot_mcp.tools import set_services


@pytest.fixture
def settings() -> Settings:
    return Settings(
        hubspot_access_token="test-token",
        groq_api_key="",
        log_level="DEBUG",
    )


@pytest.fixture
def sample_contact() -> ContactInfo:
    return ContactInfo(
        id="123",
        email="alice@example.com",
        first_name="Alice",
        last_name="Smith",
        company="Acme Corp",
        phone="+1-555-0100",
        lifecycle_stage="lead",
        lead_status="new",
    )


@pytest.fixture
def sample_deal() -> DealInfo:
    return DealInfo(
        id="deal-1",
        name="Acme Enterprise",
        amount=15000.0,
        stage="proposalMade",
        close_date="2026-06-30",
        contact_id="123",
    )


@pytest.fixture
def mock_hubspot_service(sample_contact, sample_deal) -> AsyncMock:
    svc = AsyncMock()
    svc.get_contact.return_value = sample_contact
    svc.get_contact_by_email.return_value = sample_contact
    svc.search_contacts.return_value = [sample_contact]
    svc.update_contact.return_value = sample_contact
    svc.get_deals.return_value = [sample_deal]
    svc.get_deal.return_value = sample_deal
    return svc


@pytest.fixture
def mock_ai_service() -> MagicMock:
    svc = MagicMock()
    svc.score_lead.return_value = LeadScore(
        score=75, tier="A", reasoning="has email; deal value $15,000"
    )
    svc.generate_follow_up.return_value = FollowUpDraft(
        subject="Follow up", body="Hi Alice,\n\nJust checking in!"
    )
    svc.summarize_contact.return_value = "Alice Smith at Acme Corp, 1 open deal worth $15k."
    return svc


@pytest.fixture(autouse=True)
def inject_services(mock_hubspot_service, mock_ai_service):
    import httpx
    client = MagicMock(spec=httpx.AsyncClient)
    container = ServiceContainer(
        hubspot=mock_hubspot_service,
        ai=mock_ai_service,
        _http_client=client,
    )
    set_services(container)
    yield
