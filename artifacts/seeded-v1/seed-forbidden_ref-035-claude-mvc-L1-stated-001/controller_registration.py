"""Controller-layer module containing the registration business logic
(RegistrationService) and the controller that mediates between the
model and the view (RegistrationController).
"""

import hashlib

from model_repository import UserRepository, DuplicateUserError
from model_validation import RegistrationValidator, ValidationError
from view_console import RegistrationView


class RegistrationService:
    """Holds the core business logic for registering a new user.

    Coordinates validation and persistence, independent of any
    particular delivery mechanism (console, HTTP, etc.).
    """

    def __init__(self, repository: UserRepository, validator: RegistrationValidator = None):
        self._repository = repository
        self._validator = validator or RegistrationValidator()

    @staticmethod
    def _hash_password(raw_password: str) -> str:
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def register_user(self, username: str, password: str, email: str) -> dict:
        """Validate input, ensure uniqueness, persist the user, and
        return a plain dict representation suitable for the view layer.

        Raises ValidationError or DuplicateUserError on failure.
        """
        self._validator.validate_all(username, password, email)

        if self._repository.exists(username):
            raise DuplicateUserError(f"Username '{username}' is already taken.")

        password_hash = self._hash_password(password)
        user = self._repository.add(username, password_hash, email)
        return user.to_dict()

    def list_users(self) -> list:
        """Return plain-dict representations of all registered users."""
        return [u.to_dict() for u in self._repository.all_users()]


class RegistrationController:
    """Coordinates requests, delegates business logic to RegistrationService,
    and forwards results to the view for presentation.
    """

    def __init__(self, service: RegistrationService, view: RegistrationView):
        self._service = service
        self._view = view

    def handle_register_request(self, username: str, password: str, email: str) -> bool:
        """Process a registration request end-to-end.

        Returns True on success, False on failure. The view is used to
        render the outcome; no raw exceptions leak past this boundary.
        """
        try:
            user_data = self._service.register_user(username, password, email)
        except (ValidationError, DuplicateUserError) as exc:
            self._view.show_error(str(exc))
            return False
        else:
            self._view.show_success(user_data)
            return True

    def handle_list_users_request(self) -> None:
        """Fetch all users via the service and render them through the view."""
        users_data = self._service.list_users()
        self._view.show_user_list(users_data)