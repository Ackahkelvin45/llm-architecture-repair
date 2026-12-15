"""Infrastructure layer: composition root.

Wires infrastructure adapters into application services and hands the
result to the presentation layer. This is the only place that sees every
layer at once.
"""

from application_service import RegistrationService
from infrastructure_store import InMemoryUserRepository
from presentation_api import RegistrationController


class ApplicationContainer:
    """Builds and holds the object graph for the registration feature."""

    def __init__(self) -> None:
        self.repository = InMemoryUserRepository()
        self.service = RegistrationService(self.repository)
        self.controller = RegistrationController(self.service)