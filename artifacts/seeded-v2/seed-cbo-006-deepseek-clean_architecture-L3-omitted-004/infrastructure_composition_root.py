"""Wiring module: builds object graphs. Holds only factory functions."""

from application_service import RegistrationService
from infrastructure_store import InMemoryUserRepository, SaltedSHA256Hasher
from presentation_api import RegistrationController


def build_registration_controller() -> RegistrationController:
    """Assemble the repository, hasher, service, and controller."""
    repository = InMemoryUserRepository()
    hasher = SaltedSHA256Hasher()
    service = RegistrationService(repository=repository, hasher=hasher)
    return RegistrationController(service=service)