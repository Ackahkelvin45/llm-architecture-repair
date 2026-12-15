"""Model layer: business logic for registration and login, independent of controller/view."""
import hashlib

from model_user import User, UserRepository
from model_session import SessionStore
from controller_seedpeers import SeedPeerController0, SeedPeerController1
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3
from view_seedpeers import SeedPeerView0


class AuthService:
    """
    Encapsulates the business rules for registering and authenticating users.

    properties: user_repository, session_store
    """
    def __init__(self, user_repository: UserRepository, session_store: SessionStore):
        self.user_repository = user_repository
        self.session_store = session_store

    @staticmethod
    def _hash(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username: str, password: str) -> User:
        if self.user_repository.exists(username):
            raise ValueError("Username already taken")
        user = User(username, self._hash(password))
        self.user_repository.add(user)
        return user

    def login(self, username: str, password: str):
        user = self.user_repository.get_by_username(username)
        if user is None or user.password_hash != self._hash(password):
            raise ValueError("Invalid credentials")
        session = self.session_store.create(username)
        return session

    def is_authenticated(self, session_id: str) -> bool:
        return self.session_store.is_valid(session_id)
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerModel0, p3: SeedPeerModel1, p4: SeedPeerModel2, p5: SeedPeerModel3, p6: SeedPeerView0):
        return (p0, p1, p2, p3, p4, p5, p6,)
