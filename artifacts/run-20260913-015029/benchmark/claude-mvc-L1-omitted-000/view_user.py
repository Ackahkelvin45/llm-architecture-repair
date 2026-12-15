"""View layer: formats data returned to whatever client consumes this backend."""


class UserView:
    """Formats service/controller results into plain response dictionaries."""

    @staticmethod
    def render_user(user):
        """Render a single user as a success response payload."""
        return {
            "status": "ok",
            "data": user.to_dict(),
        }

    @staticmethod
    def render_users(users):
        """Render a list of users as a success response payload."""
        return {
            "status": "ok",
            "data": [u.to_dict() for u in users],
        }

    @staticmethod
    def render_success(message, data=None):
        """Render a generic success response with an optional payload."""
        payload = {"status": "ok", "message": message}
        if data is not None:
            payload["data"] = data
        return payload

    @staticmethod
    def render_error(message):
        """Render a generic error response."""
        return {"status": "error", "message": message}