from domain_interfaces import UserRepository, NotificationGateway
from domain_entity import User


class InMemoryUserRepository(UserRepository):
    """Concrete in-memory persistence adapter implementing UserRepository.

    Provides a simple dictionary-backed storage mechanism suitable for
    tests and demonstrations of the Clean Architecture boundaries.
    """

    def __init__(self):
        self._users = {}

    def find_by_email(self, email):
        for user in self._users.values():
            if user.email == email:
                return user
        return None

    def save(self, user: User):
        self._users[user.user_id] = user
        return user


class SmtpNotificationGateway(NotificationGateway):
    """Concrete adapter that sends welcome emails via a simulated SMTP service."""

    def send_welcome_email(self, email, username):
        print(f"[SMTP] Sending welcome email to {email} for user '{username}'")