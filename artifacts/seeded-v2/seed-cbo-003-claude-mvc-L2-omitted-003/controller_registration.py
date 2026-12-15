"""
Controller layer: receives incoming requests, delegates business logic
to the RegistrationService, and uses the RegistrationView to shape the
outgoing response.
"""

from model_service import RegistrationService, ValidationError
from model_user import UserRepository
from view_response import RegistrationView, ApiResponse
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2
from model_seedpeers import SeedPeerModel0, SeedPeerModel1


class RegistrationController:
    """Coordinates registration requests between the model and the view."""

    def __init__(self, service: RegistrationService = None, view: RegistrationView = None):
        self._service = service or RegistrationService(UserRepository())
        self._view = view or RegistrationView()

    def handle_register_request(self, request: dict) -> ApiResponse:
        """
        Process a registration request.

        `request` is expected to be a dict with keys: username, email, password.
        Returns an ApiResponse ready to be sent back to the client.
        """
        username = request.get("username", "")
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            user = self._service.register_user(username, email, password)
        except ValidationError as exc:
            return self._view.render_error(str(exc))

        return self._view.render_success(user.to_dict())

    def handle_login_request(self, request: dict) -> ApiResponse:
        """Process a login request and return an ApiResponse."""
        username = request.get("username", "")
        password = request.get("password", "")

        if self._service.authenticate(username, password):
            return ApiResponse(success=True, message="Login successful.")
        return ApiResponse(success=False, message="Invalid username or password.")
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerModel0, p4: SeedPeerModel1):
        return (p0, p1, p2, p3, p4,)
