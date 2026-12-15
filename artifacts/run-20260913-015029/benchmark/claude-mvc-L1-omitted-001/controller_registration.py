"""Controller layer: orchestrates requests between the view and the model,
delegating business rules to a dedicated service class.
"""

import hashlib

from model_user import User, UserRepository
from view_console import RegistrationView


class RegistrationError(Exception):
    """Raised when a registration request violates a business rule."""


class RegistrationService:
    """Holds the business logic for registering new users.

    Responsible for validating input, ensuring uniqueness, hashing
    passwords, and persisting the resulting User via the repository.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register_user(self, username: str, email: str, password: str) -> User:
        """Validate and register a new user, returning the created User."""
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        if self._repository.exists(username):
            raise RegistrationError(f"Username '{username}' is already taken.")

        password_hash = self._hash_password(password)
        user = User(username=username, email=email, password_hash=password_hash)
        self._repository.add_user(user)
        return user

    @staticmethod
    def _validate_username(username: str) -> None:
        if not username or len(username) < 3:
            raise RegistrationError("Username must be at least 3 characters long.")

    @staticmethod
    def _validate_email(email: str) -> None:
        if "@" not in email or "." not in email:
            raise RegistrationError("Email address is not valid.")

    @staticmethod
    def _validate_password(password: str) -> None:
        if not password or len(password) < 6:
            raise RegistrationError("Password must be at least 6 characters long.")

    @staticmethod
    def _hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()


class RegistrationController:
    """Coordinates user registration requests.

    Receives raw request data (e.g. from an HTTP layer or CLI), invokes
    the RegistrationService to apply business rules, and uses the
    RegistrationView to present the outcome.
    """

    def __init__(self, service: RegistrationService, view: RegistrationView):
        self._service = service
        self._view = view

    def handle_register(self, username: str, email: str, password: str) -> bool:
        """Handle a registration request; return True on success."""
        try:
            user = self._service.register_user(username, email, password)
        except RegistrationError as exc:
            self._view.show_error(str(exc))
            return False
        else:
            self._view.show_success(user.username)
            return True

    def handle_list_users(self) -> None:
        """Handle a request to list all registered users."""
        users = self._service._repository.all_users()
        self._view.show_user_list(users)


def build_default_controller() -> RegistrationController:
    """Factory wiring together model, view and controller with defaults."""
    repository = UserRepository()
    service = RegistrationService(repository)
    view = RegistrationView()
    return RegistrationController(service, view)


if __name__ == "__main__":
    controller = build_default_controller()

    controller.handle_register("alice", "alice@example.com", "s3cret1")
    controller.handle_register("al", "bademail", "123")  # invalid username & email & password
    controller.handle_register("alice", "alice2@example.com", "anotherpwd")  # duplicate
    controller.handle_register("bobby", "bob@example.com", "strongpass")

    controller.handle_list_users()