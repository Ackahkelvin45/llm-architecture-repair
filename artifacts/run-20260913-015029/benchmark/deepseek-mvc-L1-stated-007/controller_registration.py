"""HTTP-style controller for the user registration feature.

This module belongs to the *controller* layer. It bridges view input
and the model's service layer. It may import both model and view.
"""

from model_services import RegistrationService
from view_presenter import RegistrationPresenter, ValidationErrorView


class RegistrationController:
    """Coordinates registration requests between view and service."""

    def __init__(self, service: RegistrationService,
                 presenter: RegistrationPresenter = None,
                 error_view: ValidationErrorView = None):
        self._service = service
        self._presenter = presenter or RegistrationPresenter()
        self._error_view = error_view or ValidationErrorView()

    def post_register(self, request):
        """Handle a registration request and return a rendered response.

        :param request: dict with keys ``username``, ``email`` and
            ``password``.
        """
        missing = [key for key in ("username", "email", "password")
                   if not request.get(key)]
        if missing:
            return self._error_view.render(
                "missing fields: " + ", ".join(missing)
            )

        result = self._service.register(
            request["username"], request["email"], request["password"]
        )
        return self._presenter.render(result.to_dict())