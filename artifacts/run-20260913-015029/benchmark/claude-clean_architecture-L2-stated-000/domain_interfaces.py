"""Domain-level interfaces (ports) that outer layers must implement.

These abstractions belong to the domain because the business rules define
what capabilities are required, without caring how they are fulfilled.
"""

from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Port describing persistence operations required by the domain.

    properties: port
    """

    @abstractmethod
    def find_by_email(self, email: str):
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError


class NotificationGateway(ABC):
    """Port describing an outbound integration used to notify users.

    This is an integration boundary to an external system (e.g. email
    provider). It lives in the domain as an abstract contract; concrete
    external communication is implemented by infrastructure.

    properties: external
    """

    @abstractmethod
    def send_welcome_message(self, email: str, display_name: str) -> None:
        raise NotImplementedError