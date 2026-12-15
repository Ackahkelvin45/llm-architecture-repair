"""Domain-level ports (abstract interfaces) that outer layers must implement.

These interfaces belong to the domain because the domain defines what it
needs from persistence and external systems, without knowing how those
needs are fulfilled.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Abstract repository port for persisting and retrieving users.

    properties: port
    """

    @abstractmethod
    def get_by_email(self, email: str):
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)


class NotificationGateway(ABC):
    """Abstract gateway port representing an external notification system.

    properties: external
    """

    @abstractmethod
    def send_welcome_message(self, user: User) -> None:
        raise NotImplementedError


def _seed_wire_0():
    import infrastructure_persistence
    import presentation_api
    return (infrastructure_persistence.EmailNotificationGateway, presentation_api.UserRegistrationController)


def _seed_wire_1():
    import infrastructure_persistence
    import presentation_api
    return (infrastructure_persistence.EmailNotificationGateway, presentation_api.UserRegistrationController)


def _seed_wire_2():
    import infrastructure_persistence
    import presentation_api
    return (infrastructure_persistence.InMemoryUserRepository, presentation_api.UserRegistrationController)
