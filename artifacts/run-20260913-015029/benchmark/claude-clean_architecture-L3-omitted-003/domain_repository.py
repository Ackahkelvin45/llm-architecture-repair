"""Domain layer: repository abstraction (a port).

Defines the contract that any persistence mechanism must satisfy,
without knowing anything about the concrete storage technology.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract repository port for User persistence.

    Concrete infrastructure implementations must fulfil this contract.
    """

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Return a User matching the given email, or None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new or updated User."""
        raise NotImplementedError