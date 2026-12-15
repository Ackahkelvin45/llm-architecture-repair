"""Domain entities and value objects for user registration.

Lives at the innermost layer; knows nothing about frameworks, storage,
or transport concerns.
"""


class User:
    """A registered user of the system (domain entity)."""

    def __init__(self, user_id: int, email: str, display_name: str) -> None:
        self.user_id = user_id
        self.email = email
        self.display_name = display_name

    def __repr__(self) -> str:
        return f"User(id={self.user_id!r}, email={self.email!r})"


class RegistrationResult:
    """Outcome of a registration attempt (domain value object)."""

    def __init__(self, ok: bool, user: User | None = None, error: str | None = None) -> None:
        self.ok = ok
        self.user = user
        self.error = error