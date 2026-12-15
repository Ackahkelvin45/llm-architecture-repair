"""Controller module.

Wires together model and view: UserRegistrationService implements the
business logic, while UserController exposes an entry point that
mimics handling an incoming request and returns view-rendered output.
"""

from model_user import User, UserRepository
from model_validation import UserValidator, ValidationError
from view_user import UserView


class UserRegistrationService:
    """Business logic for registering new users.

    Coordinates validation and persistence; this is the class where
    the actual "business rules" of the feature live.
    """

    def __init__(self, repository: UserRepository, validator: UserValidator):
        self._repository = repository
        self._validator = validator

    def register(self, username: str, email: str, password: str) -> User:
        """Validate input, ensure uniqueness, create and store a User.

        Raises ValidationError on bad input or duplicate username.
        """
        self._validator.validate(username, email, password)

        if self._repository.exists(username):
            raise ValidationError([f"username '{username}' is already taken"])

        password_hash = User.hash_password(password)
        user = User(username=username, email=email, password_hash=password_hash)
        self._repository.add(user)
        return user


class UserController:
    """Handles incoming registration requests.

    Translates raw request-like input into calls on the service layer
    and delegates response formatting to the view layer.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request_data: dict) -> dict:
        """Process a registration request dict and return a view-rendered result."""
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        try:
            user = self._service.register(username, email, password)
            return UserView.render_success(user.to_dict())
        except ValidationError as exc:
            return UserView.render_error(str(exc), exc.errors)