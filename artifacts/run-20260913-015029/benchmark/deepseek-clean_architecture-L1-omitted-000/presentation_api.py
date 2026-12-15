"""Presentation layer: a thin HTTP-style facade over the application service."""
from application_service import UserService
from domain_entity import DomainError


class UserApi:
    """A small request/response facade used as the system's entry point.

    It translates (dict) requests into application-service calls and
    converts domain errors into structured error responses.
    """

    def __init__(self, service: UserService) -> None:
        self._service = service

    def post_register(self, payload: dict):
        """Handle 'POST /users' by registering a new user."""
        try:
            user = self._service.register_user(
                user_id=payload.get("user_id", ""),
                name=payload.get("name", ""),
                email=payload.get("email", ""),
            )
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}
        return {"status": 201, "body": user.to_dict()}

    def get_user(self, user_id: str):
        """Handle 'GET /users/<id>'."""
        try:
            user = self._service.get_user(user_id)
        except DomainError as exc:
            return {"status": 404, "error": str(exc)}
        return {"status": 200, "body": user.to_dict()}

    def post_deactivate(self, user_id: str):
        """Handle 'POST /users/<id>/deactivate'."""
        try:
            user = self._service.deactivate_user(user_id)
        except DomainError as exc:
            return {"status": 404, "error": str(exc)}
        return {"status": 200, "body": user.to_dict()}

    def get_users(self):
        """Handle 'GET /users'."""
        users = [u.to_dict() for u in self._service.list_users()]
        return {"status": 200, "body": users}