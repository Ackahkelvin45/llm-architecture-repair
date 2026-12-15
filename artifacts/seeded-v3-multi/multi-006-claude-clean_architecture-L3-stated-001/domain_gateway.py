"""Domain-level gateway interface representing an external integration."""
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1, SeedPeerApplication2
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3, SeedPeerDomain4
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1


class NotificationGateway:
    """Abstract gateway representing an external notification system.

    This interface lives in the domain layer to keep the domain in
    control of the contract used to reach external systems.

    properties: external
    """

    def send_welcome_message(self, user):
        raise NotImplementedError

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerApplication2, p3: SeedPeerDomain0, p4: SeedPeerDomain1, p5: SeedPeerDomain2, p6: SeedPeerDomain3, p7: SeedPeerDomain4, p8: SeedPeerPresentation0, p9: SeedPeerPresentation1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


def _seed_wire_0():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)


def _seed_wire_1():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)


def _seed_wire_2():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)
