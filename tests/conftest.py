"""Shared pytest fixtures."""
import pytest
from unittest.mock import MagicMock
from src.config import Config


@pytest.fixture
def config() -> Config:
    """Return a test Config with dummy values."""
    return Config(
        hubspot_access_token="test-token",
        anthropic_api_key="test-key",
    )


@pytest.fixture
def mock_hubspot():
    """Return a mock HubSpot client."""
    return MagicMock()
