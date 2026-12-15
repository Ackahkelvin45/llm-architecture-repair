"""Infrastructure layer persistence adapter for the user registration feature."""

from domain_entity import User, UserRepository
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1, SeedPeerPresentation2, SeedPeerPresentation3


class InMemoryUserRepository(UserRepository):
    """
    In-memory implementation of the UserRepository interface, standing in
    for a real database adapter.
    """

    def __init__(self):
        self._storage = {}

    def save(self, user: User) -> None:
        self._storage[user.email] = user

    def find_by_email(self, email: str):
        return self._storage.get(email)
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerInfrastructure0, p4: SeedPeerInfrastructure1, p5: SeedPeerPresentation0, p6: SeedPeerPresentation1, p7: SeedPeerPresentation2, p8: SeedPeerPresentation3):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
