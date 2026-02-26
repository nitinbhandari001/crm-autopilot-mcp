"""Multi-provider AI service with heuristic fallback."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
import structlog
from openai import OpenAI
from ..config import Settings
from ..models import ContactInfo, DealInfo, FollowUpDraft, LeadScore

log = structlog.get_logger(__name__)


@dataclass
class LLMProvider:
    name: str
    client: OpenAI
    model: str


class AIService:
    def __init__(self, providers: list[LLMProvider]) -> None:
        self._providers = providers

    @classmethod
    def from_settings(cls, settings: Settings) -> "AIService":
        providers: list[LLMProvider] = []

        if settings.groq_api_key:
            providers.append(LLMProvider(
                name="groq",
                client=OpenAI(
                    api_key=settings.groq_api_key,
                    base_url="https://api.groq.com/openai/v1",
                ),
                model="llama-3.1-8b-instant",
            ))

        if settings.gemini_api_key:
            providers.append(LLMProvider(
                name="gemini",
                client=OpenAI(
                    api_key=settings.gemini_api_key,
                    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                ),
                model="gemini-2.0-flash",
            ))

        if settings.openrouter_api_key:
            providers.append(LLMProvider(
                name="openrouter",
                client=OpenAI(
                    api_key=settings.openrouter_api_key,
                    base_url="https://openrouter.ai/api/v1",
                ),
                model="meta-llama/llama-3.1-8b-instruct:free",
            ))

        log.info("ai_providers_configured", count=len(providers))
        return cls(providers)

    def _call_llm(self, system: str, user: str) -> Optional[str]:
        for provider in self._providers:
            try:
                resp = provider.client.chat.completions.create(
                    model=provider.model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    max_tokens=512,
                    temperature=0.3,
                )
                text = resp.choices[0].message.content
                log.info("llm_success", provider=provider.name)
                return text
            except Exception as exc:
                log.warning("llm_failed", provider=provider.name, error=str(exc))
        return None

    # ------------------------------------------------------------------
    # Heuristic fallbacks
    # ------------------------------------------------------------------

    @staticmethod
    def _heuristic_score(contact: ContactInfo, deals: list[DealInfo]) -> LeadScore:
        score = 0
        reasons = []

        if contact.email:
            score += 20
            reasons.append("has email")
        if contact.phone:
            score += 10
            reasons.append("has phone")
        if contact.company:
            score += 10
            reasons.append("has company")
        if contact.first_name and contact.last_name:
            score += 10
            reasons.append("full name")

        total_deal_value = sum(d.amount or 0 for d in deals)
        if total_deal_value > 10000:
            score += 30
            reasons.append(f"deal value ${total_deal_value:,.0f}")
        elif total_deal_value > 1000:
            score += 15
            reasons.append(f"deal value ${total_deal_value:,.0f}")

        if deals:
            score += 10
            reasons.append(f"{len(deals)} deal(s)")

        score = min(score, 100)
        tier = "A" if score >= 70 else "B" if score >= 40 else "C"
        return LeadScore(
            score=score,
            tier=tier,
            reasoning="; ".join(reasons) or "minimal data",
        )

    @staticmethod
    def _heuristic_follow_up(contact: ContactInfo) -> FollowUpDraft:
        name = contact.first_name or "there"
        return FollowUpDraft(
            subject=f"Following up with {contact.full_name}",
            body=(
                f"Hi {name},\n\n"
                "I wanted to follow up and see if there's anything I can help you with.\n\n"
                "Looking forward to connecting!\n\nBest regards"
            ),
        )

    @staticmethod
    def _heuristic_summary(contact: ContactInfo, deals: list[DealInfo]) -> str:
        lines = [f"Contact: {contact.full_name}"]
        if contact.email:
            lines.append(f"Email: {contact.email}")
        if contact.company:
            lines.append(f"Company: {contact.company}")
        if deals:
            total = sum(d.amount or 0 for d in deals)
            lines.append(f"Deals: {len(deals)} (total ${total:,.0f})")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def score_lead(self, contact: ContactInfo, deals: list[DealInfo]) -> LeadScore:
        system = (
            "You are a CRM analyst. Score the lead 0-100 and assign tier A/B/C. "
            "Respond with JSON: {\"score\": int, \"tier\": str, \"reasoning\": str}"
        )
        user = f"Contact: {contact.model_dump()}\nDeals: {[d.model_dump() for d in deals]}"
        raw = self._call_llm(system, user)
        if raw:
            try:
                import json
                data = json.loads(raw.strip().strip("```json").strip("```"))
                return LeadScore(
                    score=int(data["score"]),
                    tier=str(data["tier"]),
                    reasoning=str(data["reasoning"]),
                    provider=self._providers[0].name if self._providers else "unknown",
                )
            except Exception:
                pass
        return self._heuristic_score(contact, deals)

    def generate_follow_up(self, contact: ContactInfo, context: str = "") -> FollowUpDraft:
        system = (
            "You are a sales assistant. Write a short, personalized follow-up email. "
            "Respond with JSON: {\"subject\": str, \"body\": str}"
        )
        user = f"Contact: {contact.model_dump()}\nContext: {context}"
        raw = self._call_llm(system, user)
        if raw:
            try:
                import json
                data = json.loads(raw.strip().strip("```json").strip("```"))
                return FollowUpDraft(
                    subject=str(data["subject"]),
                    body=str(data["body"]),
                    provider=self._providers[0].name if self._providers else "unknown",
                )
            except Exception:
                pass
        return self._heuristic_follow_up(contact)

    def summarize_contact(self, contact: ContactInfo, deals: list[DealInfo]) -> str:
        system = "You are a CRM assistant. Write a concise 2-3 sentence contact summary."
        user = f"Contact: {contact.model_dump()}\nDeals: {[d.model_dump() for d in deals]}"
        raw = self._call_llm(system, user)
        if raw:
            return raw.strip()
        return self._heuristic_summary(contact, deals)
