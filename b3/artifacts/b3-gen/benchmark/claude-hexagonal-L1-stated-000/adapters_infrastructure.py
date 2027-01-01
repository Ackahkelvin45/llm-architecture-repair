"""Infrastructure adapters implementing the repository and notification ports."""
from ports_repository import UserRepositoryPort
from ports_notification import NotificationPort


class InMemoryUserRepository(UserRepositoryPort):
    """In-memory adapter implementing UserRepositoryPort for demo/testing purposes."""

    def __init__(self):
        self._users_by_id = {}
        self._emails = set()

    def add(self, user):
        self._users_by_id[user.user_id] = user
        self._emails.add(user.email)

    def exists_by_email(self, email: str) -> bool:
        return email in self._emails

    def get_by_id(self, user_id: str):
        return self._users_by_id.get(user_id)


class ConsoleNotificationAdapter(NotificationPort):
    """Adapter implementing NotificationPort by printing to the console."""

    def send_welcome(self, user):
        print(f"[notification] Welcome email sent to {user.email} (user_id={user.user_id})")