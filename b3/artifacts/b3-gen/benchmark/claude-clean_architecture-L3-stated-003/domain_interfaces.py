from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Abstract persistence port for storing and retrieving users.

    Defined inward (in the domain layer) so that outer layers must adapt
    to this contract rather than the reverse.

    properties: port
    """

    @abstractmethod
    def find_by_email(self, email):
        raise NotImplementedError

    @abstractmethod
    def save(self, user):
        raise NotImplementedError


class NotificationGateway(ABC):
    """Abstract gateway for dispatching notifications to an external system.

    This is a domain-level port describing an integration with the outside
    world (e.g. an email provider) without depending on any concrete
    infrastructure or presentation detail.

    properties: external
    """

    @abstractmethod
    def send_welcome_message(self, user):
        raise NotImplementedError