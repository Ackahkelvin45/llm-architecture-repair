"""Controller layer: orchestrates requests, delegates business rules, and
returns view-formatted responses for the user registration feature."""

from model_user import User, UserRepository, PasswordHasher
from view_user import UserView


class UserRegistrationService:
    """Holds the core business logic for registering new users."""

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, username: str, email: str, password: str) -> User:
        """Validate input, enforce uniqueness rules, and persist a new user.

        Raises ValueError if the input is invalid or the user already exists.
        """
        self._validate_fields(username, email, password)

        if self._repository.find_by_username(username):
            raise ValueError(f"Username '{username}' is already taken.")

        if self._repository.find_by_email(email):
            raise ValueError(f"Email '{email}' is already registered.")

        password_hash = PasswordHasher.hash(password)
        user = User(username=username, email=email, password_hash=password_hash)
        self._repository.add(user)
        return user

    @staticmethod
    def _validate_fields(username: str, email: str, password: str) -> None:
        """Apply basic validation rules shared by all registration requests."""
        if not username or len(username) < 3:
            raise ValueError("Username must be at least 3 characters long.")
        if not email or "@" not in email:
            raise ValueError("A valid email address is required.")
        if not password or len(password) < 6:
            raise ValueError("Password must be at least 6 characters long.")


class UserController:
    """Receives incoming requests and coordinates service and view layers."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request_data: dict) -> dict:
        """Process a registration request dict and return a formatted response."""
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self._service.register(username, email, password)
            return UserView.render_success(user.to_dict())
        except ValueError as exc:
            return UserView.render_error(str(exc))

    def handle_list_users(self) -> dict:
        """Process a request to list all registered users."""
        users = self._service._repository.all()
        return UserView.render_user_list(users)