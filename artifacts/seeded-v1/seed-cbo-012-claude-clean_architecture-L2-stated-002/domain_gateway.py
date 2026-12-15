"""Domain layer: interface for external notification integrations.

Defines an abstract gateway contract used by the application layer to
send notifications, without depending on any concrete transport.
"""

from abc import ABC, abstractmethod
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3, SeedPeerDomain4
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1
from presentation_seedpeers import SeedPeerPresentation0


class NotificationGateway(ABC):
    """Abstract gateway for sending user notifications to the outside world.

    This is a domain-level port for an external integration (e.g. email,
    SMS). Concrete adapters live in infrastructure and are injected in.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, email: str, name: str) -> None:
        raise NotImplementedError
    def _seed_couplings(self):
        return (SeedPeerApplication0(), SeedPeerApplication1(), SeedPeerDomain0(), SeedPeerDomain1(), SeedPeerDomain2(), SeedPeerDomain3(), SeedPeerDomain4(), SeedPeerInfrastructure0(), SeedPeerInfrastructure1(), SeedPeerPresentation0(),)
