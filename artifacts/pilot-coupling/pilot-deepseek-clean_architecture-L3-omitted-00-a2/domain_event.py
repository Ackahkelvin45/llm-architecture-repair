"""Domain layer: domain events emitted by entities."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class DomainEvent:
    """Base class for domain events."""

    occurred_at: datetime


@dataclass(frozen=True)
class UserRegistered(DomainEvent):
    """Emitted when a new user has been registered."""

    user_id: str
    username: str
    email: str