import re
import uuid

from core_domain import User, RegistrationError, UserRepository
from ports_api import RegistrationInputPort, RegistrationRequest, RegistrationResponse


class UserRegistrationService(RegistrationInputPort):
    """Business logic service implementing the user registration use case.

    properties: stateless
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, request: RegistrationRequest) -> RegistrationResponse:
        if not self._is_valid_email(request.email):
            raise RegistrationError(f"Invalid email: {request.email}")

        existing = self._repository.find_by_email(request.email)
        if existing is not None:
            raise RegistrationError(f"Email already registered: {request.email}")

        user_id = str(uuid.uuid4())
        user = User(user_id=user_id, email=request.email, username=request.username)
        self._repository.save(user)

        return RegistrationResponse(
            user_id=user.user_id,
            email=user.email,
            username=user.username,
        )

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        return re.match(pattern, email) is not None