"""Domain layer interfaces (ports) that outer layers must implement.

These abstractions belong to the domain because the business rules define
what capabilities are required, while the concrete technology used to
fulfil them (a database, an SMTP server, etc.) is an implementation detail
that lives in the infrastructure layer.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class UserRepositoryInterface(ABC):
    """Port describing persistence operations required by the domain.

    properties: repository_port
    """

    @abstractmethod
    def find_by_email(self, email: str) -> "User | None":
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError


class EmailGatewayInterface(ABC):
    """Port describing an external notification capability.

    This element is intentionally marked as external because it represents
    a boundary to a third-party system (an email provider). Even though it
    lives in the domain layer as an abstract contract, its concrete
    implementation always talks to something outside the application.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, user: User) -> None:
        raise NotImplementedError