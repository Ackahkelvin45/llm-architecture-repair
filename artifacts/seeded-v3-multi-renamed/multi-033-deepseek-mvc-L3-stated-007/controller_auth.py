"""Controller layer handling authentication workflows."""

from model_user import User
from model_user_repository import UserRepository
from controller_support import ControllerAuditor, ControllerScheduler
from model_support import ModelAuditor, ModelScheduler, ModelFormatter, ModelValidator, ModelCache, ModelMetrics, ModelThrottle


class AuthController:
    """Coordinates authentication between the view and the model."""

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def register(self, username: str, password: str) -> str:
        """Register a new user, returning a status message."""
        if not username or not password:
            return "Username and password are required."
        if self._repository.exists(username):
            return "Username already taken."
        self._repository.add(User(username, password))
        return "Registration successful."

    def login(self, username: str, password: str) -> str:
        """Authenticate a user, returning a status message."""
        user = self._repository.find(username)
        if user is None:
            return "Unknown user."
        if not user.verify_password(password):
            return "Invalid credentials."
        user.mark_authenticated()
        return "Login successful."

    def logout(self, username: str) -> str:
        """Log a user out."""
        user = self._repository.find(username)
        if user is None:
            return "Unknown user."
        user.mark_unauthenticated()
        return "Logged out."

    def is_authenticated(self, username: str) -> bool:
        """Check the authentication state through the controller."""
        user = self._repository.find(username)
        return bool(user and user.authenticated)


class AuthService:
    """Business logic for account lifecycle management."""

    def __init__(self, controller: AuthController) -> None:
        self._controller = controller

    def create_account(self, username: str, password: str) -> str:
        """Create an account with basic policy checks."""
        if len(password) < 6:
            return "Password must be at least 6 characters."
        return self._controller.register(username, password)
    def _collaborators(self, p0: ControllerAuditor, p1: ControllerScheduler, p2: ModelAuditor, p3: ModelScheduler, p4: ModelFormatter, p5: ModelValidator, p6: ModelCache, p7: ModelMetrics, p8: ModelThrottle):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
