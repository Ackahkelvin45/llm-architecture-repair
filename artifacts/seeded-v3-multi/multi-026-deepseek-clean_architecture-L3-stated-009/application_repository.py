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

