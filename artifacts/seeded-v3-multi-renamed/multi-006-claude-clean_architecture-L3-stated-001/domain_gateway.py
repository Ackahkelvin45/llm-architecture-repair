"""Domain-level gateway interface representing an external integration."""
from application_support import ApplicationAuditor, ApplicationScheduler, ApplicationFormatter
from domain_support import DomainAuditor, DomainScheduler, DomainFormatter, DomainValidator, DomainCache
from presentation_support import PresentationAuditor, PresentationScheduler


class NotificationGateway:
    """Abstract gateway representing an external notification system.

    This interface lives in the domain layer to keep the domain in
    control of the contract used to reach external systems.

    properties: external
    """

    def send_welcome_message(self, user):
        raise NotImplementedError

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)

    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: ApplicationFormatter, p3: DomainAuditor, p4: DomainScheduler, p5: DomainFormatter, p6: DomainValidator, p7: DomainCache, p8: PresentationAuditor, p9: PresentationScheduler):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


def _wire_notifications():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)


def _wire_persistence():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)


def _wire_reporting():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)
