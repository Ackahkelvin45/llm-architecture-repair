"""Core domain model for user registration.

Pure business rules: no frameworks, no I/O. Imported by the application
service through a port, and knowable to nothing outside the core.
"""


class User:
    """A registered user of the system with a validated email."""

    def __init__(self, user_id: str, email: str, display_name: str) -> None:
        if not email or "@" not in email:
            raise ValueError(f"invalid email: {email!r}")
        if not display_name.strip():
            raise ValueError("display_name must not be blank")
        self.user_id = user_id
        self.email = email
        self.display_name = display_name

    def rename(self, new_display_name: str) -> None:
        """Change the user's display name after validating it."""
        if not new_display_name.strip():
            raise ValueError("display_name must not be blank")
        self.display_name = new_display_name

    def to_dict(self) -> dict:
        """Return a plain representation suitable for adapters."""
        return {
            "user_id": self.user_id,
            "email": self.email,
            "display_name": self.display_name,
        }