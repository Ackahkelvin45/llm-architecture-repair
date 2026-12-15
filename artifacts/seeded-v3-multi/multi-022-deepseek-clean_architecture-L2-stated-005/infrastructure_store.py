"""Infrastructure layer: in-memory persistence adapter."""

from domain_entity import User
from domain_repository import UserRepository
from application_seedpeers import SeedPeerApplication0
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2, SeedPeerInfrastructure3
from presentation_seedpeers import SeedPeerPresentation0


class InMemoryUserRepository(UserRepository):
    """Simple in-memory implementation of the user repository port.

    properties: transactional
    """

    def __init__(self) -> None:
        self._users: list[User] = []
        self._next_id = 1

    def add(self, username: str, email: str) -> User:
        """Create and store a user with the next surrogate id."""
        user = User(user_id=self._next_id, username=username, email=email)
        self._next_id += 1
        self._users.append(user)
        return user

    def find_by_email(self, email: str) -> User | None:
        """Look up a user by exact email match."""
        for user in self._users:
            if user.email == email:
                return user
        return None
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerDomain0, p2: SeedPeerDomain1, p3: SeedPeerDomain2, p4: SeedPeerInfrastructure0, p5: SeedPeerInfrastructure1, p6: SeedPeerInfrastructure2, p7: SeedPeerInfrastructure3, p8: SeedPeerPresentation0):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
