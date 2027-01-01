from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Abstract repository port for persisting User entities.

    Defined in the domain layer so that application/use-case code can
    depend on it without knowing about concrete infrastructure.

    properties: port
    """

    @abstractmethod
    def save(self, user: User):
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str):
        raise NotImplementedError


class NotificationGateway(ABC):
    """Abstract gateway for sending notifications to users via an
    external channel (e.g. email/SMS provider).

    This port lives in the domain layer; concrete, external-facing
    implementations are provided by infrastructure adapters.

    properties: external
    """

    @abstractmethod
    def send_welcome_message(self, user: User):
        raise NotImplementedError