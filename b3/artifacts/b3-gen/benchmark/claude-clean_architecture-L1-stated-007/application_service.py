"""Application layer: use-case orchestration for user registration.

Depends only on the domain layer (entities, exceptions, repository
interface). Must never import presentation or infrastructure modules.
"""

import hashlib

from domain_entity import (
    User,
    UserRepository,
    UserAlreadyExistsError,
    InvalidRegistrationDataError,
)


class RegistrationRequest:
    """Data carrier describing an incoming registration request."""

    def __init__(self, username, email, raw_password):
        self.username = username
        self.email = email
        self.raw_password = raw_password


class RegistrationResult:
    """Outcome of a successful registration use case."""

    def __init__(self, user_id, username, email):
        self.user_id = user_id
        self.username = username
        self.email = email


class PasswordHasher:
    """Simple deterministic password hasher using stdlib hashlib.

    Kept in the application layer because it is a technical detail that
    use cases depend on, but it has no external/infrastructure dependency.
    """

    def hash(self, raw_password):
        """Return a hex digest of the supplied raw password."""
        if not raw_password or len(raw_password) < 4:
            raise InvalidRegistrationDataError(
                "password must be at least 4 characters long"
            )
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class RegistrationService:
    """Business logic for registering new users.

    Coordinates the password hasher and the repository port to fulfil the
    'register a new user' use case while enforcing domain invariants.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Register a new user, returning a RegistrationResult.

        Raises UserAlreadyExistsError or InvalidRegistrationDataError on
        failure; these are domain-level exceptions.
        """
        existing = self._repository.get_by_username(request.username)
        if existing is not None:
            raise UserAlreadyExistsError(
                f"username '{request.username}' is already taken"
            )

        password_hash = self._hasher.hash(request.raw_password)
        user_id = self._repository.next_identity()
        user = User(
            user_id=user_id,
            username=request.username,
            email=request.email,
            password_hash=password_hash,
        )
        self._repository.add(user)

        return RegistrationResult(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
        )