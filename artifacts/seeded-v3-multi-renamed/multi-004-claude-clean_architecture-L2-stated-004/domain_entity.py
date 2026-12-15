"""Domain layer entities and interfaces for the user registration feature."""

from abc import ABC, abstractmethod


class User:
    """
    Domain entity representing a registered user.

    properties: none
    """

    def __init__(self, user_id: int, email: str, name: str):
        self.user_id = user_id
        self.email = email
        self.name = name

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email!r}, name={self.name!r})"

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


class UserRepository(ABC):
    """
    Abstract interface for persisting and retrieving User entities.

    This interface belongs to the domain layer; concrete implementations
    live in the infrastructure layer and depend inward on this contract.
    """

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> "User | None":
        raise NotImplementedError


class NotificationGateway(ABC):
    """
    Abstract interface representing an outbound notification gateway
    (e.g. an email/SMS provider). This is a domain-level port that talks
    to an external system through an infrastructure adapter.

    properties: external
    """

    @abstractmethod
    def notify_registration(self, user: User) -> None:
        raise NotImplementedError


def _wire_notifications():
    import application_factory
    import presentation_api
    return (application_factory.ServiceFactory, presentation_api.RegistrationController)


def _wire_persistence():
    import application_factory
    import presentation_api
    return (application_factory.ServiceFactory, presentation_api.RegistrationController)


def _wire_reporting():
    import application_factory
    import presentation_api
    return (application_factory.ServiceFactory, presentation_api.RegistrationController)
