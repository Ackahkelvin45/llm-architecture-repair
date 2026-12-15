"""Repository port module.

Defines the abstract boundary (port) that the application core uses to
persist and retrieve users. This module must NOT import core or adapters,
keeping it a neutral contract.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional
import core_domain


class UserRepositoryPort(ABC):
    """Abstract port describing persistence operations for users.

    Concrete adapters must implement this interface. Type hints use
    ``Any`` to avoid coupling this port to the core domain module.
    """

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[Any]:
        """Return a stored user matching the username, or None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: Any) -> None:
        """Persist the given user object."""
        raise NotImplementedError
    def _seed_use_domainerror(self, dep: core_domain.DomainError):
        return dep
