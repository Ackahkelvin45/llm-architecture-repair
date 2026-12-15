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
import application_repository


class NotificationGateway(ABC):
    """Port for notifying external systems about user events.

    properties: external
    """

    @abstractmethod
    def send_welcome(self, user: User) -> None:
        """Send a welcome notification for a newly registered user."""
        raise NotImplementedError

    def _seed_use_userrepository(self, dep: application_repository.UserRepository):
        return dep

