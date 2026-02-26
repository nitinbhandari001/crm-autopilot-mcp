"""Domain exceptions for CRM Autopilot."""


class CRMAutoError(Exception):
    """Base exception."""


class HubSpotAPIError(CRMAutoError):
    def __init__(self, status_code: int, msg: str) -> None:
        self.status_code = status_code
        super().__init__(f"HubSpot {status_code}: {msg}")


class ContactNotFoundError(HubSpotAPIError):
    def __init__(self, contact_id: str) -> None:
        super().__init__(404, f"Contact {contact_id!r} not found")


class DealNotFoundError(HubSpotAPIError):
    def __init__(self, deal_id: str) -> None:
        super().__init__(404, f"Deal {deal_id!r} not found")


class RateLimitError(HubSpotAPIError):
    def __init__(self, retry_after: int = 10) -> None:
        self.retry_after = retry_after
        super().__init__(429, f"Rate limited, retry after {retry_after}s")


class ValidationError(CRMAutoError):
    """Invalid input data."""


class AIServiceError(CRMAutoError):
    """All AI providers failed."""
