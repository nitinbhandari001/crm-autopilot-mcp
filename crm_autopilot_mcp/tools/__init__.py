"""Shared service accessor for tool modules."""
from __future__ import annotations
from typing import Optional
from ..services import ServiceContainer

_services: Optional[ServiceContainer] = None


def get_services() -> ServiceContainer:
    if _services is None:
        raise RuntimeError("Services not initialised — call set_services() first")
    return _services


def set_services(container: ServiceContainer) -> None:
    global _services
    _services = container
