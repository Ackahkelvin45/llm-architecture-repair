"""Domain-level port for external communication with users."""

from abc import ABC, abstractmethod
from domain_entity import User


class EmailGateway(ABC):
    """
    Abstract gateway describing how the domain dispatches welcome
    notifications to users through an external mail delivery system.
    The concrete delivery mechanism (SMTP, third-party API, etc.) is
    provided by an infrastructure adapter.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, user: User):
        """Send a welcome email to the given user."""
        raise NotImplementedError