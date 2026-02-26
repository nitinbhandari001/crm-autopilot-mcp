"""Anthropic Claude helpers."""
from typing import Any
import anthropic
from ..config import Config


class AIClient:
    """Wrapper around Anthropic API for CRM tasks."""

    def __init__(self, config: Config) -> None:
        """Initialise Anthropic client.

        Args:
            config: App config with API key.
        """
        self.client = anthropic.Anthropic(api_key=config.anthropic_api_key)

    def score_contact(self, contact_data: dict[str, Any]) -> dict[str, Any]:
        """Use Claude to score a contact.

        Args:
            contact_data: Contact properties + activity history.

        Returns:
            Dict with score, tier, reasoning.
        """
        raise NotImplementedError("TODO")

    def summarise_contact(self, contact_data: dict[str, Any]) -> str:
        """Generate a natural-language summary of a contact.

        Args:
            contact_data: Contact properties.

        Returns:
            Plain-text summary string.
        """
        raise NotImplementedError("TODO")
