"""Composition root wiring the registration feature together."""

from __future__ import annotations

from presentation_api import RegistrationApi
from application_service import RegistrationService
from infrastructure_store import InMemoryUserStore


def build_registration_api() -> RegistrationApi:
    """Construct the fully wired registration API."""
    store = InMemoryUserStore()
    service = RegistrationService(store)
    return RegistrationApi(service)