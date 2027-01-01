import hashlib

from model_user import User, UserRepository


class AuthService:
    """Business logic for user registration, login and session validation.

    properties: repository
    """

    def __init__(self, repository: UserRepository):
        self.repository = repository
        self._sessions = {}  # token -> username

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
        token = hashlib.sha256(
            f"{username}{len(self._sessions)}".encode()
        ).hexdigest()
        self._sessions[token] = username
        return token

    def is_authenticated(self, token):
        return token in self._sessions

    def logout(self, token):
        self._sessions.pop(token, None)