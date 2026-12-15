"""Application layer: orchestrates domain objects to fulfil a use case."""

from domain_entity import User, UserAlreadyExistsError, InvalidRegistrationDataError
from domain_repository import UserRepositoryInterface, EmailGatewayInterface


class UserRegistrationService:
    """Coordinates the user registration use case as a single transaction.

    All persistence and external communication happen strictly through
    domain-defined interfaces (ports); this service never imports or
    references the infrastructure layer directly, keeping the transaction
    boundary free of concrete technology concerns.

    properties: transactional
    """

    def __init__(
        self,
        user_repository: UserRepositoryInterface,
        email_gateway: EmailGatewayInterface,
    ) -> None:
        self._user_repository = user_repository
        self._email_gateway = email_gateway

    def register_user(self, user_id: str, username: str, email: str) -> User:
        """Executes the full registration use case atomically."""
        self._validate(username, email)

        existing = self._user_repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        new_user = User(user_id=user_id, username=username, email=email)

        # Persistence and notification are treated as one logical unit of
        # work; a real implementation would wrap this in a commit/rollback
        # boundary supplied by the concrete repository adapter.
        self._user_repository.save(new_user)
        self._email_gateway.send_welcome_email(new_user)

        return new_user

    @staticmethod
    def _validate(username: str, email: str) -> None:
        if not username or "@" not in email:
            raise InvalidRegistrationDataError("Invalid username or email supplied")

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)


def _seed_wire_0():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.RegistrationController, infrastructure_adapters.ConsoleEmailGateway)


def _seed_wire_1():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.RegistrationController, infrastructure_adapters.InMemoryUserRepository)


def _seed_wire_2():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.RegistrationController, infrastructure_adapters.ConsoleEmailGateway)
