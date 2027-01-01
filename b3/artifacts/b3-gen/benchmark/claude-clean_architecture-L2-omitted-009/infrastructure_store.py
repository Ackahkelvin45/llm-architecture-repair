"""Infrastructure layer: concrete adapters implementing application ports.

This module provides an in-memory user repository and a console-based
notification gateway. In a real system these would be replaced by a
database adapter and an email/SMS provider, without changing the
application or domain layers.
"""

from application_ports import UserRepository, NotificationGateway


class InMemoryUserRepository(UserRepository):
    """A volatile, dictionary-backed implementation of UserRepository."""

    def __init__(self):
        self._users_by_email = {}
        self._users_by_id = {}
        self._next_id = 1

    def find_by_email(self, email_value):
        """Return a stored User matching the given email, or None."""
        return self._users_by_email.get(email_value)

    def save(self, user):
        """Store the user, indexed both by id and by email."""
        self._users_by_email[user.email.value] = user
        self._users_by_id[user.user_id] = user
        return user

    def next_identity(self):
        """Produce a simple incrementing integer identifier."""
        new_id = self._next_id
        self._next_id += 1
        return new_id


class ConsoleNotificationGateway(NotificationGateway):
    """A notification adapter that prints messages to stdout."""

    def __init__(self):
        self.sent_messages = []

    def send_welcome_message(self, email_value):
        """Record and print a welcome message for the given email."""
        message = f"Welcome email sent to {email_value}"
        self.sent_messages.append(message)
        print(message)