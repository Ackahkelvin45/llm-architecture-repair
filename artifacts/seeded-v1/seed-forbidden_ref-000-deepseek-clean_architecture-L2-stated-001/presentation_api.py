"""
Presentation layer: a thin request handler exposing the registration
use case. It depends inward on application contracts only and never on
concrete infrastructure.
"""

from application_port import (
    PasswordHasher,
    RegistrationNotifier,
    UserRepository,
)
from application_service import UserRegistrationService
from domain_entity import UserAlreadyExistsError
import infrastructure_store


class RegistrationController:
    """
    Translates inbound requests into application service calls and
    converts results or errors into transport-neutral responses.
    """

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        notifier: RegistrationNotifier,
    ) -> None:
        self._service = UserRegistrationService(
            user_repository, password_hasher, notifier
        )
        self._seed_inmemoryuserrepository = infrastructure_store.InMemoryUserRepository()

    def handle_register(self, email: str, password: str) -> dict:
        """Handle a registration request and return a response dict."""
        try:
            user = self._service.register(email, password)
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}
        except ValueError as exc:
            return {"status": 400, "error": str(exc)}
        return {"status": 201, "user_id": user.user_id, "email": user.email}

    def _seed_get_inmemoryuserrepository(self):
        return self._seed_inmemoryuserrepository


def build_controller(
    user_repository: UserRepository,
    password_hasher: PasswordHasher,
    notifier: RegistrationNotifier,
) -> RegistrationController:
    """Composition helper so callers wire dependencies from the outside."""
    return RegistrationController(user_repository, password_hasher, notifier)