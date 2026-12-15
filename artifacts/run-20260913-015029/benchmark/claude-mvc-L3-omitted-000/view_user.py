"""Presentation/view layer for the user registration feature.

Responsible only for formatting data for output (e.g. as response
payloads). Contains no business logic and no persistence access.
"""


class UserView:
    """Formats user-related data and messages for client responses.

    In a real web application, these methods might produce JSON
    responses; here they return plain dictionaries that a controller
    can serialize however it needs.
    """

    @staticmethod
    def render_success(user):
        """Render a successful registration response for a given user."""
        return {
            "status": "success",
            "data": user.to_dict(),
            "message": f"User '{user.username}' registered successfully.",
        }

    @staticmethod
    def render_error(message):
        """Render a generic error response with the given message."""
        return {
            "status": "error",
            "data": None,
            "message": message,
        }

    @staticmethod
    def render_user_list(users):
        """Render a list of users as a response payload."""
        return {
            "status": "success",
            "data": [u.to_dict() for u in users],
            "message": f"{len(users)} user(s) found.",
        }