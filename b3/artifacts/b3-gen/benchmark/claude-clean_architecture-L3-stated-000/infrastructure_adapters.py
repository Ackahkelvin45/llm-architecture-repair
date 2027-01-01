from domain_entity import User
from domain_interfaces import UserRepository, NotificationGateway


class InMemoryUserRepository(UserRepository):
    """Concrete in-memory implementation of the UserRepository port.

    properties: none
    """

    def __init__(self):
        self._users_by_email = {}

    def find_by_email(self, email: str) -> User:
        return self._users_by_email.get(email)

    def save(self, user: User) -> None:
        self._users_by_email[user.email] = user


class EmailNotificationGateway(NotificationGateway):
    """Concrete adapter that sends welcome emails through a (simulated)
    external mail provider.

    properties: external
    """

    def __init__(self):
        self._sent_log = []

    def send_welcome_email(self, email: str) -> None:
        # In a real system this would call out to an external SMTP/API service.
        self._sent_log.append(email)
        print(f"[EmailNotificationGateway] welcome email sent to {email}")