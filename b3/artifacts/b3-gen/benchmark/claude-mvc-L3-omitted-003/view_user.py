"""View module: formats data for presentation to API/CLI clients."""


class UserView:
    """Renders responses related to user registration.

    The view layer knows nothing about business rules or storage; it
    only knows how to turn results (or errors) produced by the
    controller/service into a presentable, structured format.
    """

    def render_success(self, user_data: dict) -> dict:
        """Build a success response payload for a newly registered user."""
        return {
            "status": "success",
            "message": "User registered successfully",
            "data": user_data,
        }

    def render_error(self, message: str) -> dict:
        """Build an error response payload."""
        return {
            "status": "error",
            "message": message,
            "data": None,
        }

    def render_user_list(self, users: list) -> dict:
        """Build a response payload listing users."""
        return {
            "status": "success",
            "message": f"{len(users)} user(s) found",
            "data": users,
        }