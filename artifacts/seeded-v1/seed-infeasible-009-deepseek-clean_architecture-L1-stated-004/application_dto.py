"""Data transfer objects shared between presentation and application layers.

These objects decouple the inbound web payload shape from the domain model.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class RegistrationRequest:
    """A request to register a new user, free of any web framework types."""

    email: str
    password: str
    display_name: str


@dataclass
class RegistrationResult:
    """Outcome of a registration attempt, carrying either a user or an error."""

    succeeded: bool
    user_id: Optional[str] = None
    email: Optional[str] = None
    error: Optional[str] = None