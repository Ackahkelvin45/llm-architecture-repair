"""View layer: formats data for presentation to a client (e.g. as JSON-like dicts)."""
import model_user


class RegistrationView:
    """Builds response payloads describing the outcome of registration attempts."""

    def render_success(self, user):
        """Format a successful registration response."""
        return {
            "status": "success",
            "message": f"User '{user.username}' registered successfully.",
            "data": user.to_dict(),
        }

    def render_error(self, message):
        """Format an error response with a human-readable message."""
        return {
            "status": "error",
            "message": message,
            "data": None,
        }

    def render_user(self, user):
        """Format a response for a single retrieved user, or a not-found message."""
        if user is None:
            return {
                "status": "error",
                "message": "User not found.",
                "data": None,
            }
        return {
            "status": "success",
            "message": "User retrieved successfully.",
            "data": user.to_dict(),
        }
    def _seed_use_user(self, dep: model_user.User):
        return dep
