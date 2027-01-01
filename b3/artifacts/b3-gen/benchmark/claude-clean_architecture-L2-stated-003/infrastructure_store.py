from domain_entity import User
from domain_repository import UserRepository, NotificationGateway


class InMemoryUserRepository(UserRepository):
    """In-memory concrete implementation of the UserRepository port.

    properties: none
    """

    def __init__(self):
        self._users_by_email: dict[str, User] = {}

    def find_by_email(self, email: str) -> User | None:
        """Return a stored user matching the given email, if any."""
        return self._users_by_email.get(email)

    def save(self, user: User) -> None:
        """Store the user keyed by email."""
        self._users_by_email[user.email] = user


class EmailNotificationGateway(NotificationGateway):
    """Concrete notification gateway simulating an external email provider.

    properties: external
    """

    def __init__(self):
        self.sent_messages: list[str] = []

    def send_welcome_message(self, user: User) -> None:
        """Simulate sending a welcome email to the user."""
        message = f"Welcome, {user.name}! A confirmation was sent to {user.email}."
        self.sent_messages.append(message)
        print(f"[EmailNotificationGateway] {message}")