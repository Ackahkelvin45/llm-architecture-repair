"""View layer: formats controller results into response-ready structures."""

from typing import Dict
from model_user import User


class UserView:
    """Renders User-related outcomes into plain dictionaries.

    Keeping rendering logic here means the controller never needs to
    know the exact shape of the API response, and the model never
    needs to know about presentation concerns at all.
    """

    def render_success(self, user: User) -> Dict:
        """Build a success payload for a newly registered user."""
        return {
            "status": "success",
            "code": 201,
            "data": user.to_dict(),
        }

    def render_error(self, message: str, code: int = 400) -> Dict:
        """Build an error payload describing why registration failed."""
        return {
            "status": "error",
            "code": code,
            "message": message,
        }

    def render_conflict(self, message: str) -> Dict:
        """Build a conflict payload for duplicate-username errors."""
        return {
            "status": "error",
            "code": 409,
            "message": message,
        }