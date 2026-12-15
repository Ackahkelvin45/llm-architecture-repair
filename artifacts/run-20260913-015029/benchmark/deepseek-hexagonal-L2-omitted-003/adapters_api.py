"""Driving adapter exposing user registration over a thin CLI boundary."""

from core_models import User
from ports_use_cases import RegisterUserUseCasePort


class UserRegistrationCli:
    """Driving adapter that translates CLI-ish requests into use-case calls."""

    def __init__(self, use_case: RegisterUserUseCasePort) -> None:
        self._use_case = use_case

    def handle(self, name: str, email: str) -> str:
        """Invoke the registration use case and render a text response."""
        try:
            user: User = self._use_case.register(name, email)
        except ValueError as exc:
            return f"ERROR: {exc}"
        return f"OK: registered {user.name} <{user.email}> with id={user.user_id}"