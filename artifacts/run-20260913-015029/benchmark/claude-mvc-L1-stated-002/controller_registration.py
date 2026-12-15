"""Controller layer: coordinates requests between the view and the model
service layer. Controllers may import both model and view modules.
"""

from model_service import UserRegistrationService
from model_entities import UserValidationError, DuplicateUserError, UserRepository
from view_response import RegistrationView


class RegistrationController:
    """Handles incoming registration requests.

    Translates raw input into service calls and delegates response
    formatting to the view layer.
    """

    def __init__(self, service: UserRegistrationService = None, view: RegistrationView = None):
        self.service = service or UserRegistrationService(UserRepository())
        self.view = view or RegistrationView()

    def handle_register(self, username: str, email: str, password: str) -> dict:
        """Process a registration request and return a rendered response."""
        try:
            user = self.service.register(username, email, password)
            return self.view.render_success(user.to_dict())
        except (UserValidationError, DuplicateUserError) as exc:
            return self.view.render_error(str(exc))

    def handle_list_users(self) -> dict:
        """Process a request to list all registered users."""
        users = self.service.list_users()
        return self.view.render_user_list([u.to_dict() for u in users])