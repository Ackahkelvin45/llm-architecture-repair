import hashlib
import secrets

from model_user import User, UserRepository


class AuthService:
    """
    Holds the core business logic for registering users, authenticating
    credentials, and validating session tokens. This is the central
    'Service' class for the feature.
    """
    def __init__(self, repository=None):
        self._repository = repository or UserRepository()
        self._sessions = {}  # token -> username

    def register(self, username, password):
        if self._repository.exists(username):
            raise ValueError("User already exists")
        password_hash = self._hash(password)
        user = User(username, password_hash)
        self._repository.add(user)
        return user

    def login(self, username, password):
        user = self._repository.get(username)
        if user is None or user.password_hash != self._hash(password):
            raise ValueError("Invalid credentials")
        token = secrets.token_hex(16)
        self._sessions[token] = username
        return token

    def is_token_valid(self, token):
        return token in self._sessions

    @staticmethod
    def _hash(password):
        return hashlib.sha256(password.encode()).hexdigest()