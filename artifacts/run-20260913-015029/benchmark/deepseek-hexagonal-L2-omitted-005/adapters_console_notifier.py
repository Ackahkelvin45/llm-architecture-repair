"""Console adapter implementing the WelcomeNotifier port."""

from core_models import User
from ports_notifier import WelcomeNotifier


class ConsoleWelcomeNotifier(WelcomeNotifier):
    """A notifier that prints welcome messages to standard output."""

    def __init__(self) -> None:
        self.sent_messages = []

    def send_welcome(self, user: User) -> None:
        """Print a welcome message and record it for inspection."""
        message = f"Welcome aboard, {user.name}! Your account ({user.email}) is ready."
        self.sent_messages.append(message)
        print(message)