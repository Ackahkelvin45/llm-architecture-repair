"""Presentation layer: translates external requests into application calls."""

from typing import Dict, Any

from application_service import UserRegistrationService, RegistrationError
from presentation_dto import RegisterUserRequest, RegisterUserResponse


class UserRegistrationController:
    """Adapts inbound request data to application service operations."""

    def __init__(self, service: UserRegistrationService) -> None:
        self._service = service

    def register_user(self, payload: Dict[str, Any]) -> RegisterUserResponse:
        """Handle a raw registration payload and return a response DTO."""
        request = RegisterUserRequest(
            username=payload.get("username", ""),
            email=payload.get("email", ""),
            password=payload.get("password", ""),
        )
        try:
            user = self._service.register_user(
                username=request.username,
                email=request.email,
                password=request.password,
            )
        except RegistrationError as exc:
            return RegisterUserResponse(
                user_id="", username=request.username, email=request.email,
                error=str(exc),
            )
        return RegisterUserResponse(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
        )