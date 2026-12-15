"""
Infrastructure layer: in-memory adapter implementing the repository port and
an external notification adapter implementing the domain gateway.
"""

from domain_entity import User
from domain_gateway import NotificationGateway
from application_repository import UserRepository
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1, SeedPeerApplication2
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1


class InMemoryUserStore(UserRepository):
    """In-memory persistence adapter for users."""

    def __init__(self):
        self._by_email = {}
        self._by_id = {}

    def find_by_email(self, email: str):
        return self._by_email.get(email)

    def save(self, user: User) -> None:
        self._by_email[str(user.email)] = user
        self._by_id[user.user_id] = user

    def find_by_id(self, user_id: str):
        return self._by_id.get(user_id)

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerApplication2, p3: SeedPeerDomain0, p4: SeedPeerDomain1, p5: SeedPeerDomain2, p6: SeedPeerInfrastructure0, p7: SeedPeerPresentation0, p8: SeedPeerPresentation1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)


class LoggingNotificationGateway(NotificationGateway):
    """External notification adapter that logs welcome messages."""

    def __init__(self):
        self.sent = []

    def send_welcome(self, user: User) -> None:
        message = f"Welcome, {user.display_name}!"
        self.sent.append(message)
        print(f"[notification] {message}")

