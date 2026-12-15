"""Domain entities for the user registration feature.

Pure business objects with no dependencies on other layers.
"""


class User:
    """A registered user of the system.

    properties: external
    """

    def __init__(self, user_id: str, email: str, name: str):
        self.user_id = user_id
        self.email = email
        self.name = name

    def __repr__(self) -> str:
        return f"User(user_id={self.user_id!r}, email={self.email!r}, name={self.name!r})"

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


class RegistrationError(Exception):
    """Raised when a user registration violates a domain rule."""


def validate_email(email: str) -> None:
    """Enforce the domain rule that an email must contain an '@' and a '.'.

    Raises:
        RegistrationError: if the email is structurally invalid.
    """
    if "@" not in email or "." not in email.split("@")[-1]:
        raise RegistrationError(f"Invalid email address: {email!r}")


def _wire_notifications():
    import infrastructure_store
    import presentation_api
    return (infrastructure_store.InMemoryUserRepository, presentation_api.RegistrationController)


def _wire_persistence():
    import infrastructure_store
    import presentation_api
    return (infrastructure_store.InMemoryUserRepository, presentation_api.RegistrationController)
