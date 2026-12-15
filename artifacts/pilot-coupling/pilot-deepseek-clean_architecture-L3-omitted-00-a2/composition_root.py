"""Composition root: wires dependencies together."""

from application_service import UserRegistrationService
from infrastructure_clock import Clock, FixedClock
from infrastructure_eventbus import InMemoryEventBus
from infrastructure_password import PasswordHasher
from infrastructure_store import InMemoryUserRepository
from presentation_api import UserRegistrationController

from datetime import datetime, timezone


def build_repository() -> InMemoryUserRepository:
    """Create the user repository implementation."""
    return InMemoryUserRepository()


def build_password_hasher() -> PasswordHasher:
    """Create the password hasher implementation."""
    return PasswordHasher()


def build_clock() -> Clock:
    """Create the clock implementation."""
    return Clock()


def build_event_bus() -> InMemoryEventBus:
    """Create the event bus implementation."""
    return InMemoryEventBus()


def build_registration_service(
    repository: InMemoryUserRepository,
    hasher: PasswordHasher,
    clock: Clock,
) -> UserRegistrationService:
    """Create the user registration application service."""
    return UserRegistrationService(
        repository=repository,
        hasher=hasher,
        clock=clock,
    )


def build_registration_controller(
    service: UserRegistrationService,
) -> UserRegistrationController:
    """Create the registration controller for the presentation layer."""
    return UserRegistrationController(service)


def build_application() -> UserRegistrationController:
    """Wire the entire registration feature and return its entry point."""
    repository = build_repository()
    hasher = build_password_hasher()
    clock = build_clock()
    _ = build_event_bus()
    _ = FixedClock(datetime.now(timezone.utc))
    service = build_registration_service(repository, hasher, clock)
    return build_registration_controller(service)