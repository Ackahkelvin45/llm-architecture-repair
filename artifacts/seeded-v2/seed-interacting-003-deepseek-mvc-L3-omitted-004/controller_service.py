"""Service layer: the business logic behind user registration."""


class UserService:
    """Coordinates user creation, validation and persistence."""

    def __init__(self, user_repository, user_factory):
        self._user_repository = user_repository
        self._user_factory = user_factory

    def register_user(self, username, email, password):
        """Create and store a new user, raising ValueError on bad input."""
        if not username or not username.strip():
            raise ValueError("username is required")
        if not email or not email.strip():
            raise ValueError("email is required")
        if not password or len(password) < 6:
            raise ValueError("password must be at least 6 characters")

        if self._user_repository.find_by_email(email) is not None:
            raise ValueError("email already registered")

        user = self._user_factory.create(username, email, password)
        if not user.is_valid():
            raise ValueError("user data failed domain validation")

        return self._user_repository.save(user)

    def get_user(self, user_id):
        """Return a stored user by id, or None."""
        return self._user_repository.find_by_id(user_id)

    def list_users(self):
        """Return all registered users."""
        return self._user_repository.list_all()