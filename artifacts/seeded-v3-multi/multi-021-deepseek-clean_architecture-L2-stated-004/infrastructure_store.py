"""In-memory persistence adapter implementing the domain repository port."""

from domain_entity import User
from domain_repository import UserRepository
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1, SeedPeerApplication2
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2
from presentation_seedpeers import SeedPeerPresentation0


class InMemoryUserRepository(UserRepository):
    """Simple in-memory implementation of UserRepository.

    properties: transactional
    """

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def save(self, user: User) -> None:
        self._users[user.email] = user

    def find_by_email(self, email: str) -> User | None:
        return self._users.get(email)
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerApplication2, p3: SeedPeerDomain0, p4: SeedPeerDomain1, p5: SeedPeerInfrastructure0, p6: SeedPeerInfrastructure1, p7: SeedPeerInfrastructure2, p8: SeedPeerPresentation0):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
