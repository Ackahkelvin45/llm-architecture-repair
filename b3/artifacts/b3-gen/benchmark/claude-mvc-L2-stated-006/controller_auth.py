"""controller_auth.py"""
import uuid

from model_user import User, UserStore
from controller_interface import SessionCheckerInterface


class UserService:
    """Business logic for registering and authenticating users.

    properties: store
    """

    def __init__(self, store=None):
        self.store = store or UserStore()

    def register_user(self, username, password):
        if not username or not password:
            raise ValueError("username and password are required")
        user = User(username, User.hash_password(password))
        self.store.add(user)
        return user

    def authenticate_user(self, username, password):
        user = self.store.get(username)
        if user is None:
            return None
        if not user.verify_password(password):
            return None
        return user


class AuthController(SessionCheckerInterface):
    """Coordinates requests between the view layer and the UserService,
    and owns the session lifecycle (login/logout/token checks).

    properties: sessions
    """

    def __init__(self, user_service=None):
        self.user_service = user_service or UserService()
        self.sessions = {}

    def handle_register(self, username, password):
        user = self.user_service.register_user(username, password)
        return {"status": "registered", "username": user.username}

    def handle_login(self, username, password):
        user = self.user_service.authenticate_user(username, password)
        if user is None:
            return {"status": "error", "message": "invalid credentials"}
        token = str(uuid.uuid4())
        self.sessions[token] = user.username
        return {"status": "ok", "token": token}

    def handle_logout(self, session_token):
        self.sessions.pop(session_token, None)
        return {"status": "logged_out"}

    def is_authenticated(self, session_token):
        return session_token in self.sessions

    def get_username(self, session_token):
        return self.sessions.get(session_token)


def create_auth_controller():
    """Composition-root style factory wiring the controller layer together."""
    return AuthController(UserService(UserStore()))


if __name__ == "__main__":
    # Simple manual wiring/demo of the controller layer.
    controller = create_auth_controller()
    print(controller.handle_register("alice", "s3cret"))
    login_result = controller.handle_login("alice", "s3cret")
    print(login_result)
    token = login_result.get("token")
    print("authenticated?", controller.is_authenticated(token))
    print(controller.handle_logout(token))
    print("authenticated?", controller.is_authenticated(token))