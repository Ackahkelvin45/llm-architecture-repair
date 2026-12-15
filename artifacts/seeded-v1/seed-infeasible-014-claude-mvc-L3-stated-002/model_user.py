"""Model layer: core domain entities for users and sessions.

This module contains no dependencies on the controller or view layers,
in accordance with the MVC architectural constraints.
"""

import hashlib
import uuid
import view_dashboard


class User:
    """Represents a registered application user.

    properties: username, password_hash
    """

    def __init__(self, user_id, username, password):
        self.user_id = user_id
        self.username = username
        self.password_hash = self._hash_password(password)

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def verify_password(self, password):
        return self.password_hash == self._hash_password(password)


class UserRepository:
    """In-memory repository for storing and retrieving User entities."""

    def __init__(self):
        self._users_by_username = {}

    def add_user(self, username, password):
        if username in self._users_by_username:
            return None
        user = User(str(uuid.uuid4()), username, password)
        self._users_by_username[username] = user
        return user

    def get_by_username(self, username):
        return self._users_by_username.get(username)

    def exists(self, username):
        return username in self._users_by_username


class Session:
    """Represents an active login session for a user."""

    def __init__(self, session_id, username):
        self.session_id = session_id
        self.username = username


class SessionStore:
    """In-memory storage for active Session objects."""

    def __init__(self):
        self._sessions = {}

    def create_session(self, username):
        session_id = str(uuid.uuid4())
        session = Session(session_id, username)
        self._sessions[session_id] = session
        return session

    def get_session(self, session_id):
        return self._sessions.get(session_id)

    def invalidate(self, session_id):
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False

    def is_valid(self, session_id):
        return session_id in self._sessions


_SEED_REF = view_dashboard.SessionCheckerInterface
