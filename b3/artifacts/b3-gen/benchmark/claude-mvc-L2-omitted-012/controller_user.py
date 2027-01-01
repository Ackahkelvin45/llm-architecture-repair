"""Controller layer: mediates between incoming requests, the model, and the view."""

from model_service import UserRegistrationService, ValidationError, DuplicateUserError
from view_user import UserView


class UserController:
    """Handles user-related requests, delegating business logic to the service
    and formatting responses through the view."""

    def __init__(self, service: UserRegistrationService, view: UserView):
        self._service = service
        self._view = view

    def handle_register(self, request):
        """Process a registration request dict and return a rendered response."""
        username = request.get("username", "")
        email = request.get("email", "")
        password = request.get("password", "")
        try:
            user = self._service.register_user(username, email, password)
            return self._view.render_success(user)
        except ValidationError as error:
            return self._view.render_error(str(error), code="validation_error")
        except DuplicateUserError as error:
            return self._view.render_error(str(error), code="duplicate_error")

    def handle_get_user(self, request):
        """Process a get-user-by-id request dict and return a rendered response."""
        user_id = request.get("user_id")
        user = self._service.get_user(user_id)
        if user is None:
            return self._view.render_error("User not found.", code="not_found")
        return self._view.render_success(user)

    def handle_list_users(self, request):
        """Process a list-users request and return a rendered response."""
        users = self._service.list_users()
        return self._view.render_user_list(users)