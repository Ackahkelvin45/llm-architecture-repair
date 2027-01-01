from domain_repository import UserRepository, NotificationGateway


class InMemoryUserRepository(UserRepository):
    """Infrastructure adapter persisting users in an in-memory dict.

    Implements the domain-defined UserRepository port.

    properties: persistence
    """

    def __init__(self):
        self._users = {}

    def save(self, user):
        self._users[user.username] = user

    def find_by_username(self, username):
        return self._users.get(username)


class ConsoleEmailNotificationGateway(NotificationGateway):
    """Infrastructure adapter that sends a welcome message to an external
    channel (standing in for an SMTP/email provider integration).

    properties: external
    """

    def send_welcome_message(self, user):
        print(f"[email] Welcome {user.username} <{user.email}>!")