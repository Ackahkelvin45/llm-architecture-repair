"""Domain-level gateway interface representing an external integration."""


class NotificationGateway:
    """Abstract gateway representing an external notification system.

    This interface lives in the domain layer to keep the domain in
    control of the contract used to reach external systems.

    properties: external
    """

    def send_welcome_message(self, user):
        raise NotImplementedError


def _seed_wire_0():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)


def _seed_wire_1():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)
