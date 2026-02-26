"""Pydantic v2 domain models."""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, ConfigDict


class ContactInfo(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company: Optional[str] = None
    phone: Optional[str] = None
    lifecycle_stage: Optional[str] = None
    lead_status: Optional[str] = None

    @property
    def full_name(self) -> str:
        parts = filter(None, [self.first_name, self.last_name])
        return " ".join(parts) or "(no name)"


class DealInfo(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: Optional[str] = None
    amount: Optional[float] = None
    stage: Optional[str] = None
    close_date: Optional[str] = None
    contact_id: Optional[str] = None


class ActivityLog(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    type: str
    body: Optional[str] = None
    timestamp: Optional[str] = None
    contact_id: Optional[str] = None


class LeadScore(BaseModel):
    model_config = ConfigDict(frozen=True)

    score: int
    tier: str
    reasoning: str
    provider: str = "heuristic"


class ContactUpdate(BaseModel):
    model_config = ConfigDict(frozen=True)

    contact_id: str
    properties: dict[str, str]


class FollowUpDraft(BaseModel):
    model_config = ConfigDict(frozen=True)

    subject: str
    body: str
    provider: str = "heuristic"
