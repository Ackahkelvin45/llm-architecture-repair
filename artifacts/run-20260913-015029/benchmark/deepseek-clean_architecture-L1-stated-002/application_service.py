"""Application services orchestrating domain use cases.

The service layer coordinates the domain entities and the gateway ports
to fulfil a use case. It imports the domain and the application gateway,
but never the presentation or infrastructure layers.
"""

from dataclasses import dataclass

from application_gateway import UserRepository
from domain_entity import RegistrationError, User


@dataclass(frozen=True)
class RegistrationRequest:
    """Input data required to register a new user."""

    email: str
    display_name: str


@dataclass(frozen=True)
class RegistrationResult:
    """Output data describing a successful registration."""

    user_id: int
    email: str
    display_name: str


class RegistrationService:
    """Business logic for registering new users.

    This service enforces use-case level rules (such as email uniqueness)
    on top of the invariants already guaranteed by the User entity.
    """

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Register a new user from the given request.

        Raises a domain RegistrationError if the email is already taken
        or if the request does not satisfy the domain invariants.
        """
        normalized_email = request.email.strip().lower()

        if self._repository.find_by_email(normalized_email) is not None:
            raise RegistrationError(
                f"Email '{normalized_email}' is already registered."
            )

        try:
            user = User(
                user_id=self._repository.next_id(),
                email=normalized_email,
                display_name=request.display_name.strip(),
            )
        except ValueError as error:
            raise RegistrationError(str(error)) from error

        stored = self._repository.save(user)
        return RegistrationResult(
            user_id=stored.user_id,
            email=stored.email,
            display_name=stored.display_name,
        )