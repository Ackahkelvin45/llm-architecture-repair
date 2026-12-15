"""Controller layer: business logic (Service) and request handling (Controller)."""

from model_user import User, UserRepository
from view_user import UserView


class UserRegistrationService:
    """Holds the business logic for validating and registering new users."""

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, username: str, email: str, raw_password: str) -> User:
        """Validate input and register a new user.

        Raises:
            ValueError: if validation fails or username already exists.
        """
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(raw_password)

        if self._repository.exists(username):
            raise ValueError(f"Username '{username}' is already taken.")

        password_hash = User.hash_password(raw_password)
        user = User(username=username, email=email, password_hash=password_hash)
        self._repository.save(user)
        return user

    def authenticate(self, username: str, raw_password: str) -> bool:
        """Check whether the given credentials match a stored user."""
        user = self._repository.find_by_username(username)
        if user is None:
            return False
        return user.password_hash == User.hash_password(raw_password)

    def _validate_username(self, username: str) -> None:
        if not username or len(username) < 3:
            raise ValueError("Username must be at least 3 characters long.")

    def _validate_email(self, email: str) -> None:
        if "@" not in email or "." not in email:
            raise ValueError("Email address is not valid.")

    def _validate_password(self, raw_password: str) -> None:
        if len(raw_password) < self.MIN_PASSWORD_LENGTH:
            raise ValueError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters long."
            )


class UserController:
    """Coordinates incoming requests, delegating to the service and the view."""

    def __init__(self, service: UserRegistrationService, view: UserView):
        self._service = service
        self._view = view

    def handle_registration(self, username: str, email: str, raw_password: str) -> dict:
        """Handle a registration request and return a rendered response."""
        try:
            user = self._service.register(username, email, raw_password)
        except ValueError as exc:
            return self._view.render_error(str(exc))
        return self._view.render_success(user.to_dict())

    def handle_login(self, username: str, raw_password: str) -> dict:
        """Handle a login request and return a rendered response."""
        if self._service.authenticate(username, raw_password):
            user = self._service._repository.find_by_username(username)
            return self._view.render_success(user.to_dict())
        return self._view.render_error("Invalid username or password.")

    def handle_lookup(self, username: str) -> dict:
        """Handle a request to look up a user by username."""
        user = self._service._repository.find_by_username(username)
        if user is None:
            return self._view.render_user_not_found(username)
        return self._view.render_success(user.to_dict())