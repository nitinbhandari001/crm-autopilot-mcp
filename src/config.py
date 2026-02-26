"""Configuration loaded from environment variables."""
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    """App configuration."""
    hubspot_access_token: str
    anthropic_api_key: str
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Config":
        """Load config from environment."""
        return cls(
            hubspot_access_token=os.environ["HUBSPOT_ACCESS_TOKEN"],
            anthropic_api_key=os.environ["ANTHROPIC_API_KEY"],
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
