"""Infrastructure layer: outbound welcome notification adapter."""

from domain_entity import User
from domain_repository import WelcomeNotifier


class ConsoleWelcomeNotifier(WelcomeNotifier):
    """Prints welcome messages, standing in for an email gateway.

    properties: external
    """

    def send_welcome(self, user: User) -> None:
        """Emit a welcome line for the given user."""
        print(f"[welcome] Hello {user.display_name()} <{user.email}>!")