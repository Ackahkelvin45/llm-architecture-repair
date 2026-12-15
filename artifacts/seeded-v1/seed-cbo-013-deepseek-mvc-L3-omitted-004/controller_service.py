"""Service layer: the business logic behind user registration."""
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2, SeedPeerController3
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2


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
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerController3, p4: SeedPeerModel0, p5: SeedPeerModel1, p6: SeedPeerModel2, p7: SeedPeerView0, p8: SeedPeerView1, p9: SeedPeerView2):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)
