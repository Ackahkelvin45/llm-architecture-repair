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

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)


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


def _seed_wire_0():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _seed_wire_1():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _seed_wire_2():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.ConsoleRegistrationNotifier)
