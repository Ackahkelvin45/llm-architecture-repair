"""Core domain module: pure business entities with no outward dependencies."""


class User:
    """Represents a registered user within the system.

    This is a pure domain entity: it has no knowledge of how it is persisted,
    transported, or displayed. It only knows how to represent itself.
    """

    def __init__(self, user_id: str, username: str, email: str) -> None:
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self) -> str:
        return f"User(id={self.user_id!r}, username={self.username!r}, email={self.email!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, User):
            return NotImplemented
        return (
            self.user_id == other.user_id
            and self.username == other.username
            and self.email == other.email
        )