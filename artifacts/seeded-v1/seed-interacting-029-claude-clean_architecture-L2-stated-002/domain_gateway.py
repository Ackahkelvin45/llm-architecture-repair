"""Domain layer: interface for external notification integrations.

Defines an abstract gateway contract used by the application layer to
send notifications, without depending on any concrete transport.
"""

from abc import ABC, abstractmethod


class NotificationGateway(ABC):
    """Abstract gateway for sending user notifications to the outside world.

    This is a domain-level port for an external integration (e.g. email,
    SMS). Concrete adapters live in infrastructure and are injected in.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, email: str, name: str) -> None:
        raise NotImplementedError


def _seed_wire_0():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)


def _seed_wire_1():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)
