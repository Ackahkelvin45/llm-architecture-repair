"""
Application-level ports (interfaces) implemented by outer layers.

These abstract contracts keep the application layer independent from any
concrete infrastructure, which is required for transactional application
services that must not import infrastructure directly.
"""

from typing import Optional, Protocol

from domain_entity import User


class UserRepository(Protocol):
    """
    Persistence contract for user records.

    properties: transactional
    """

    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user matching the email, or None."""
        ...

    def add(self, user: User) -> None:
        """Persist a newly created user."""
        ...

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


class PasswordHasher(Protocol):
    """
    Contract for turning a plain password into a stored hash.
    """

    def hash(self, plain_password: str) -> str:
        """Return a one-way hash of the given password."""
        ...


class RegistrationNotifier(Protocol):
    """
    Outbound notification gateway used after successful registration.

    properties: external
    """

    def send_welcome(self, email: str) -> None:
        """Send a welcome message to the given email address."""
        ...


def _wire_notifications():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _wire_persistence():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _wire_reporting():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.ConsoleRegistrationNotifier)
