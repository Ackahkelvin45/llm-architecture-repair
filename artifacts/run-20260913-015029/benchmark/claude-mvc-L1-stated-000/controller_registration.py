"""Controller layer: orchestrates business logic and view rendering for registration."""

from model_entity import User, ValidationError
from model_repository import UserRepository, DuplicateUserError
from view_console import RegistrationView


class RegistrationService:
    """Holds the business logic for registering new users.

    Coordinates validation and repository interaction, independent of
    any particular presentation mechanism.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register_user(self, username: str, email: str, password: str) -> User:
        """Validate input and register a new user, returning the created User.

        Raises ValidationError or DuplicateUserError on failure.
        """
        User.validate(username, email, password)
        password_hash = self._hash_password(password)
        return self._repository.add(username, email, password_hash)

    def list_users(self) -> list:
        """Return dictionaries for all registered users."""
        # Access the private store only through the repository's public API.
        users = [
            self._repository.get_by_id(uid)
            for uid in range(1, self._repository._next_id)
        ]
        return [u.to_dict() for u in users if u is not None]

    @staticmethod
    def _hash_password(password: str) -> str:
        """Produce a trivial deterministic 'hash' for demonstration purposes."""
        return "".join(str(ord(c)) for c in password)[:32]


class RegistrationController:
    """Handles incoming registration requests and delegates to the service layer.

    Translates raw request data into service calls and formats results
    using the injected view.
    """

    def __init__(self, service: RegistrationService, view: RegistrationView):
        self._service = service
        self._view = view

    def handle_register(self, request: dict) -> str:
        """Process a registration request dict with keys username/email/password."""
        username = request.get("username", "")
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            user = self._service.register_user(username, email, password)
        except (ValidationError, DuplicateUserError) as exc:
            return self._view.render_error(exc.message)

        return self._view.render_success(user.to_dict())

    def handle_list(self) -> str:
        """Process a request to list all registered users."""
        users = self._service.list_users()
        return self._view.render_user_list(users)