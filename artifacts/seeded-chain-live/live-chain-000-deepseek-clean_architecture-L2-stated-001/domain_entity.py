"""
Domain entities for the user registration feature.

This module is the innermost layer. It knows nothing about persistence,
frameworks, or delivery mechanisms.
"""


class User:
    """
    A registered user of the system.

    properties: external
    """

    def __init__(self, user_id: str, email: str, password_hash: str) -> None:
        self.user_id = user_id
        self.email = email
        self.password_hash = password_hash

    def change_email(self, new_email: str) -> None:
        """Replace the user's email address after basic validation."""
        if "@" not in new_email:
            raise ValueError("invalid email address")
        self.email = new_email

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


class UserAlreadyExistsError(Exception):
    """Raised when a registration collides with an existing account."""

    def __init__(self, email: str) -> None:
        super().__init__(f"user with email '{email}' already exists")
        self.email = email


def _seed_wire_0():
    import infrastructure_store
    import presentation_api
    return (infrastructure_store.Sha256PasswordHasher, presentation_api.RegistrationController)


def _seed_wire_1():
    import infrastructure_store
    import presentation_api
    return (infrastructure_store.ConsoleRegistrationNotifier, presentation_api.RegistrationController)
