import hashlib

from model_user import User


class UserRepository:
    """In-memory persistence store for User entities."""

    def __init__(self):
        self._users = {}

    def add(self, user):
        self._users[user.username] = user

    def get(self, username):
        return self._users.get(username)

    def exists(self, username):
        return username in self._users


class UserService:
    """Holds the business logic for registering users and managing
    login sessions.

    properties: repository
    """

    def __init__(self, repository=None):
        self.repository = repository or UserRepository()
        self._sessions = {}

    def _hash(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self, username, password):
        if self.repository.exists(username):
            raise ValueError("User already exists")
        user = User(username, self._hash(password))
        self.repository.add(user)
        return user

    def login(self, username, password):
        user = self.repository.get(username)
        if user is None or user.password_hash != self._hash(password):
            raise ValueError("Invalid credentials")
        token = hashlib.sha256((username + "token").encode()).hexdigest()
        self._sessions[token] = username
        return token

    def validate_session(self, token):
        return token in self._sessions

    def session_user(self, token):
        return self._sessions.get(token)