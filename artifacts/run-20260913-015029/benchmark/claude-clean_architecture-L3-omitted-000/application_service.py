"""Application layer: use cases (application services) that orchestrate
domain entities and ports to fulfil a specific business workflow.

This layer depends only on the domain layer's entities and abstract
ports, never on concrete infrastructure or presentation details.
"""

from dataclasses import dataclass

from domain_entity import (
    User,
    UserRepository,
    PasswordHasher,
    UserAlreadyExistsError,
    InvalidRegistrationDataError,
)


@dataclass
class RegisterUserRequest:
    """Input DTO carrying raw registration data from the outside world."""

    username: str
    email: str
    password: str


@dataclass
class RegisterUserResponse:
    """Output DTO returned after a successful registration use case."""

    user_id: str
    username: str
    email: str


class UserRegistrationService:
    """Application service implementing the 'register a new user' use case.

    Holds the core business logic orchestration: validates input,
    ensures uniqueness, hashes the password via the injected
    `PasswordHasher` port, builds a `User` entity, and persists it via
    the injected `UserRepository` port.
    """

    def __init__(self, user_repository: UserRepository, password_hasher: PasswordHasher):
        self._user_repository = user_repository
        self._password_hasher = password_hasher

    def register_user(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Execute the user registration use case.

        Raises:
            InvalidRegistrationDataError: if input data is malformed.
            UserAlreadyExistsError: if the username is already taken.
        """
        if not request.password or len(request.password) < 6:
            raise InvalidRegistrationDataError(
                "Password must be at least 6 characters long."
            )

        existing_user = self._user_repository.find_by_username(request.username)
        if existing_user is not None:
            raise UserAlreadyExistsError(
                f"Username '{request.username}' is already taken."
            )

        hashed_password = self._password_hasher.hash(request.password)
        new_user = User(
            user_id=self._user_repository.next_identity(),
            username=request.username,
            email=request.email,
            password_hash=hashed_password,
        )

        self._user_repository.save(new_user)

        return RegisterUserResponse(
            user_id=new_user.user_id,
            username=new_user.username,
            email=new_user.email,
        )