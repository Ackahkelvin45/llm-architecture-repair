"""Infrastructure layer: concrete adapters implementing domain ports."""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepositoryInterface, EmailGatewayInterface
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1, SeedPeerApplication2
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1


class InMemoryUserRepository(UserRepositoryInterface):
    """Concrete in-memory implementation of the user repository port.

    properties: persistence_adapter
    """

    def __init__(self) -> None:
        self._storage: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        for user in self._storage.values():
            if user.email == email:
                return user
        return None

    def save(self, user: User) -> None:
        self._storage[user.user_id] = user


class ConsoleEmailGateway(EmailGatewayInterface):
    """Concrete adapter that simulates sending email through an external
    provider by printing to the console.

    properties: external
    """

    def send_welcome_email(self, user: User) -> None:
        print(f"[ConsoleEmailGateway] Sending welcome email to {user.email}")
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerApplication2, p3: SeedPeerDomain0, p4: SeedPeerDomain1, p5: SeedPeerDomain2, p6: SeedPeerInfrastructure0, p7: SeedPeerPresentation0, p8: SeedPeerPresentation1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
