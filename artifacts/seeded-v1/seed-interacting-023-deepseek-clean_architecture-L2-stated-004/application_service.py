"""Application service orchestrating the user registration use case.

Depends only on domain abstractions, never on concrete infrastructure.
"""

from domain_entity import RegistrationError, User, validate_email
from domain_repository import UserRepository


class RegistrationService:
    """Use-case coordinator for registering new users.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, id_generator) -> None:
        self._repository = repository
        self._id_generator = id_generator

    def register(self, email: str, name: str) -> User:
        """Register a new user after validating domain rules.

        Args:
            email: the user's email address.
            name: the user's display name.

        Returns:
            The newly created and persisted User.

        Raises:
            RegistrationError: if the email is invalid or already taken.
        """
        validate_email(email)
        if name.strip() == "":
            raise RegistrationError("Name must not be empty")

        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise RegistrationError(f"Email already registered: {email!r}")

        user = User(user_id=self._id_generator(), email=email, name=name)
        self._repository.save(user)
        return user


def _seed_wire_0():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _seed_wire_1():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)
