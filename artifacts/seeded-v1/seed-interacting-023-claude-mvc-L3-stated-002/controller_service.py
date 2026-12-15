"""Application/business logic layer used by the controller.

Holds the core business rules for user registration and authentication.
Depends only on the model layer, never on the view layer.
"""

from model_user import UserRepository, SessionStore


class AuthService:
    """Encapsulates the business logic for registering and authenticating users.

    properties: none
    """

    def __init__(self):
        self._user_repository = UserRepository()
        self._session_store = SessionStore()

    def register(self, username, password):
        if self._user_repository.exists(username):
            return False
        user = self._user_repository.add_user(username, password)
        return user is not None

    def authenticate(self, username, password):
        user = self._user_repository.get_by_username(username)
        if user is None or not user.verify_password(password):
            return None
        session = self._session_store.create_session(username)
        return session.session_id

    def logout(self, session_id):
        return self._session_store.invalidate(session_id)

    def is_session_valid(self, session_id):
        return self._session_store.is_valid(session_id)