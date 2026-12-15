from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """
    Repository boundary interface for persisting and retrieving User entities.

    Defined in the domain layer to invert control over persistence
    concerns, following the Dependency Inversion Principle.
    """

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> User:
        raise NotImplementedError


class NotificationGateway(ABC):
    """
    Boundary interface for dispatching notifications to users through
    an external communication channel (e.g. an email/SMS provider).

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, user: User) -> None:
        raise NotImplementedError


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a duplicate user."""


def _seed_wire_0():
    import application_service
    import presentation_api
    return (application_service.UserRegistrationService, presentation_api.RegistrationController)


def _seed_wire_1():
    import application_service
    import presentation_api
    return (application_service.UserRegistrationService, presentation_api.RegistrationController)
