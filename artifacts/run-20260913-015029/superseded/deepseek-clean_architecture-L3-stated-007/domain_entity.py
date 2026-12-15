"""
Domain layer: entities and value objects for the user registration feature.
No imports from application, presentation, or infrastructure.
"""

from dataclasses import dataclass, field
from datetime import datetime
import re


@dataclass
class Email:
    """Value object representing a validated email address.

    properties: immutable
    """
    value: str

    def __post_init__(self):
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        if not re.match(pattern, self.value):
            raise ValueError(f"Invalid email address: {self.value}")

    def __str__(self):
        return self.value


@dataclass
class User:
    """Domain entity representing a registered user.

    properties: entity
    """
    user_id: str
    email: Email
    display_name: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    def rename(self, new_name: str) -> None:
        if not new_name or len(new_name.strip()) < 2:
            raise ValueError("Display name must be at least 2 characters")
        self.display_name = new_name.strip()


# domain_gateway.py
"""
Domain layer: outbound gateway interface (port) for external notifications.

properties: external

This is a domain element carrying the 'external' property. It must not import
the presentation layer. It defines the port that infrastructure adapters
implement so the application can notify external systems without depending
on infrastructure details.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class NotificationGateway(ABC):
    """Port for notifying external systems about user events.

    properties: external
    """

    @abstractmethod
    def send_welcome(self, user: User) -> None:
        """Send a welcome notification for a newly registered user."""
        raise NotImplementedError


# domain_service.py
"""
Domain layer: pure business rules for user registration.

Business logic that depends only on domain entities and value objects.
"""

from domain_entity import Email, User
import uuid


class RegistrationPolicyService:
    """Encapsulates domain rules for accepting a new user registration."""

    RESERVED_NAMES = {"admin", "root", "system"}

    def validate_registration(self, raw_email: str, display_name: str) -> Email:
        email = Email(raw_email)
        name = display_name.strip()
        if len(name) < 2:
            raise ValueError("Display name must be at least 2 characters")
        if name.lower() in self.RESERVED_NAMES:
            raise ValueError(f"Reserved display name: {name}")
        return email

    def build_user(self, email: Email, display_name: str) -> User:
        return User(
            user_id=str(uuid.uuid4()),
            email=email,
            display_name=display_name.strip(),
        )


# application_service.py
"""
Application layer: use case orchestration for user registration.

properties: transactional

This service carries the 'transactional' property. It must NOT import the
infrastructure layer directly; persistence goes through interfaces defined
inward (see domain_repository port defined below).
"""

from dataclasses import dataclass

from domain_entity import User
from domain_gateway import NotificationGateway
from domain_service import RegistrationPolicyService


@dataclass
class RegistrationResult:
    user_id: str
    email: str
    status: str


class UserRegistrationService:
    """Orchestrates the user registration use case.

    properties: transactional
    """

    def __init__(self, repository, notifier: NotificationGateway):
        # repository is any object implementing the UserRepository port
        self._repository = repository
        self._notifier = notifier
        self._policy = RegistrationPolicyService()

    def register(self, raw_email: str, display_name: str) -> RegistrationResult:
        email = self._policy.validate_registration(raw_email, display_name)
        if self._repository.find_by_email(str(email)) is not None:
            raise ValueError(f"Email already registered: {email}")
        user = self._policy.build_user(email, display_name)
        self._repository.save(user)
        self._notifier.send_welcome(user)
        return RegistrationResult(
            user_id=user.user_id,
            email=str(user.email),
            status="registered",
        )


# application_repository.py
"""
Application layer: repository port defined inward so the transactional
application service never imports infrastructure.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Persistence port for users.

    properties: port
    """

    @abstractmethod
    def find_by_email(self, email: str):
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError


# infrastructure_store.py
"""
Infrastructure layer: in-memory adapter implementing the repository port and
an external notification adapter implementing the domain gateway.
"""

from domain_entity import User
from domain_gateway import NotificationGateway
from application_repository import UserRepository


class InMemoryUserStore(UserRepository):
    """In-memory persistence adapter for users."""

    def __init__(self):
        self._by_email = {}
        self._by_id = {}

    def find_by_email(self, email: str):
        return self._by_email.get(email)

    def save(self, user: User) -> None:
        self._by_email[str(user.email)] = user
        self._by_id[user.user_id] = user

    def find_by_id(self, user_id: str):
        return self._by_id.get(user_id)


class LoggingNotificationGateway(NotificationGateway):
    """External notification adapter that logs welcome messages."""

    def __init__(self):
        self.sent = []

    def send_welcome(self, user: User) -> None:
        message = f"Welcome, {user.display_name}!"
        self.sent.append(message)
        print(f"[notification] {message}")


# presentation_api.py
"""
Presentation layer: HTTP-style API surface for user registration.

Must not import infrastructure. It depends on the application service and
receives concrete adapters via construction (dependency injection).
"""

from application_service import UserRegistrationService


class RegistrationApi:
    """Thin presentation adapter exposing the registration use case."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def post_register(self, payload: dict) -> dict:
        try:
            result = self._service.register(
                raw_email=payload.get("email", ""),
                display_name=payload.get("display_name", ""),
            )
            return {
                "status_code": 201,
                "body": {
                    "user_id": result.user_id,
                    "email": result.email,
                    "status": result.status,
                },
            }
        except ValueError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}


# presentation_main.py
"""
Composition root wiring the layers together for a runnable demo.

This module holds only factory/wiring functions; it is allowed to reference
infrastructure to assemble the object graph.
"""

from application_service import UserRegistrationService
from presentation_api import RegistrationApi


def build_api() -> RegistrationApi:
    from infrastructure_store import (
        InMemoryUserStore,
        LoggingNotificationGateway,
    )

    repository = InMemoryUserStore()
    notifier = LoggingNotificationGateway()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return RegistrationApi(service)


if __name__ == "__main__":
    api = build_api()
    print(api.post_register({"email": "alice@example.com", "display_name": "Alice"}))
    print(api.post_register({"email": "alice@example.com", "display_name": "Alice"}))
    print(api.post_register({"email": "bad-email", "display_name": "Bob"}))