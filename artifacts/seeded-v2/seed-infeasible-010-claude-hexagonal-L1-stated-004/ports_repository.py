"""Ports module: repository abstraction.

Defines the abstract interface (port) that any persistence adapter must
implement in order to be plugged into the application core. This module
must not import anything from core or adapters -- it only depends on the
standard library.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Any


class UserRepositoryPort(ABC):
    """Abstract port describing user persistence operations.

    Concrete adapters (e.g. in-memory, SQL, file-based) must implement
    this interface. The core service depends only on this abstraction,
    never on a concrete implementation.
    """

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[Any]:
        """Return the stored user matching the given email, or None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: Any) -> None:
        """Persist the given user."""
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List[Any]:
        """Return all persisted users."""
        raise NotImplementedError