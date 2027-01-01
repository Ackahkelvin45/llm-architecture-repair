"""Presentation layer: translates external requests into application calls.

This module simulates an HTTP-like controller. It depends on the
application layer's use case and DTOs, and converts domain/application
errors into presentation-appropriate response structures.
"""

from application_service import RegistrationService
from domain_entity import InvalidEmailError, UserAlreadyExistsError


class RegistrationController:
    """Handles incoming registration requests and produces responses.

    Acts as the boundary between the outside world (e.g. an HTTP
    framework) and the application's use cases. Contains no business
    logic itself -- it only adapts input/output shapes.
    """

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, request: dict) -> dict:
        """Process a registration request dict and return a response dict.

        Expected request keys: 'username', 'email', 'password'.
        Returns a dict with 'status' (int) and 'body' (dict).
        """
        try:
            username = request.get("username", "")
            email = request.get("email", "")
            password = request.get("password", "")

            result = self._service.register_user(username, email, password)

            return {
                "status": 201,
                "body": {
                    "message": "user registered successfully",
                    "user": result.to_dict(),
                },
            }
        except InvalidEmailError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except ValueError as exc:
            return {"status": 422, "body": {"error": str(exc)}}
        except Exception as exc:  # pragma: no cover - safety net
            return {"status": 500, "body": {"error": f"internal error: {exc}"}}