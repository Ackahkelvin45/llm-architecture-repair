"""Controller layer: business logic service and request controller for user registration."""

from model_user import UserRepository, User


class UserRegistrationService:
    """Business logic service handling validation and creation of new users."""

    def __init__(self, repository):
        self._repository = repository

    def register(self, username, email, password):
        """Validate input and register a new user. Returns (success, payload)."""
        errors = self._validate(username, email, password)
        if errors:
            return False, {"errors": errors}

        if self._repository.exists(username):
            return False, {"errors": ["Username already exists."]}

        password_hash = User.hash_password(password)
        user = self._repository.add(username, email, password_hash)
        return True, user.to_dict()

    def _validate(self, username, email, password):
        """Run simple validation rules against the incoming registration data."""
        errors = []
        if not username or len(username) < 3:
            errors.append("Username must be at least 3 characters.")
        if not email or "@" not in email:
            errors.append("Invalid email address.")
        if not password or len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        return errors


class UserController:
    """Controller that receives requests, delegates to the service, and returns results."""

    def __init__(self, service=None):
        self._service = service or UserRegistrationService(UserRepository())

    def handle_registration_request(self, request_data):
        """Process a registration request dict and return a result dict."""
        username = request_data.get("username", "")
        email = request_data.get("email", "")
        password = request_data.get("password", "")

        success, payload = self._service.register(username, email, password)
        return {"success": success, "data": payload}