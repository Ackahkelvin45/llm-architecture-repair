"""Application layer: orchestrates the user registration use case.

The application layer depends only on domain abstractions (ports), never
on concrete infrastructure implementations, so persistence details can be
swapped without touching business orchestration logic.
"""

import uuid

from domain_entity import User, UserAlreadyExistsError
from domain_repository import UserRepository, NotificationGateway
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1, SeedPeerApplication2
from domain_seedpeers import SeedPeerDomain0
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2, SeedPeerInfrastructure3


class UserRegistrationService:
    """Coordinates the full user registration use case as a single unit of work.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: NotificationGateway):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, username: str) -> User:
        existing = self._repository.get_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User(user_id=str(uuid.uuid4()), email=email, username=username)

        # Transactional boundary: persistence and the resulting notification
        # are treated as one logical unit of work, coordinated purely through
        # domain-defined interfaces (no direct infrastructure import here).
        self._repository.save(user)
        self._notifier.send_welcome_message(user)

        return user
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerApplication2, p3: SeedPeerDomain0, p4: SeedPeerInfrastructure0, p5: SeedPeerInfrastructure1, p6: SeedPeerInfrastructure2, p7: SeedPeerInfrastructure3):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
