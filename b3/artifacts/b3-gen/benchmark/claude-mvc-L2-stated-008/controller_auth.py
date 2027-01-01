import hashlib
import uuid

from model_user import User, UserRepository
from controller_interface import AuthInterface


class AuthService:
    """Encapsulates the business logic for registration and login.

    Coordinates with the model layer for persistence, performs
    password hashing, and manages session tokens. This is the core
    business-rule holder for the authentication feature.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository
        self._sessions = {}

    @staticmethod
    def _hash(password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register_user(self, username, password):
        hashed = self._hash(password)
        user = User(username, hashed)
        self._repository.add(user)
        return True

    def authenticate_user(self, username, password):
        user = self._repository.find(username)
        if user is None:
            return None
        if user.password_hash != self._hash(password):
            return None
        token = str(uuid.uuid4())
        self._sessions[token] = username
        return token

    def check_session(self, token):
        return token in self._sessions


class AuthController(AuthInterface):
    """Controller exposing authentication use cases to the view layer.

    Implements AuthInterface so that views may depend on the
    abstraction instead of this concrete class, delegating all
    business decisions to AuthService.
    """

    def __init__(self, service: AuthService):
        self._service = service

    def register(self, username, password):
        try:
            return self._service.register_user(username, password)
        except ValueError:
            return False

    def login(self, username, password):
        return self._service.authenticate_user(username, password)

    def is_authenticated(self, token):
        return self._service.check_session(token)


def build_controller():
    """Factory function wiring the model and controller layers together."""
    repo = UserRepository()
    service = AuthService(repo)
    return AuthController(service)


if __name__ == "__main__":
    from view_registration import RegistrationView
    from view_session import SessionView

    controller = build_controller()
    reg_view = RegistrationView(controller)
    session_view = SessionView(controller)

    reg_view.handle_registration("alice", "secret123")
    token = reg_view.handle_login("alice", "secret123")
    session_view.render_dashboard(token)
    session_view.render_dashboard("bad-token")