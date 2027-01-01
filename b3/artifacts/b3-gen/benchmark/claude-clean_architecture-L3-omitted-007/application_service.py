"""Application layer: use-case orchestration.

Contains the RegisterUserService, which coordinates domain entities and
infrastructure ports to implement the "register a new user" use case.
This module depends only on the domain layer and on application ports,
never on concrete infrastructure or presentation code.
"""

from dataclasses import dataclass

from domain_entity import Email, Password, User, DomainError
from application_ports import UserRepository, PasswordHasher, IdGenerator


class ApplicationError(Exception):
    """Base exception for application-layer (use case) failures."""


class UserAlreadyExistsError(ApplicationError):
    """Raised when attempting to register an email that is already taken."""


@dataclass
class RegisterUserRequest:
    """Input data transfer object for the register-user use case."""

    email: str
    password: str


@dataclass
class RegisterUserResponse:
    """Output data transfer object for the register-user use case."""

    user_id: str
    email: str


class RegisterUserService:
    """Business logic orchestrator implementing user registration.

    This is the primary 'Service' class: it enforces the use-case rules
    (no duplicate emails) while delegating validation details to the
    domain layer and delegating persistence/hashing/id-generation to
    infrastructure implementations of the application ports.
    """

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        id_generator: IdGenerator,
    ):
        self._users = user_repository
        self._hasher = password_hasher
        self._ids = id_generator

    def register(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Register a new user, returning a response DTO on success.

        Raises ApplicationError (or a DomainError subclass) on failure.
        """
        try:
            email = Email(request.email)
            password = Password(request.password)
        except DomainError:
            raise

        existing = self._users.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(
                f"A user with email '{email.address}' already exists"
            )

        hashed = self._hasher.hash(password.raw_value)
        new_id = self._ids.new_id()
        user = User(user_id=new_id, email=email, password_hash=hashed)

        self._users.save(user)

        return RegisterUserResponse(user_id=user.user_id, email=user.email.address)