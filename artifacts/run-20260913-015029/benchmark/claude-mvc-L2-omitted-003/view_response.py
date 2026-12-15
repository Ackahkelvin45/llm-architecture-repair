"""
View layer: formats data returned by controllers into presentable
responses (here, simple dictionaries suitable for JSON serialization
or console display).
"""


class ApiResponse:
    """Represents a structured response returned to a client."""

    def __init__(self, success: bool, message: str, data: dict = None):
        self.success = success
        self.message = message
        self.data = data or {}

    def to_dict(self) -> dict:
        """Serialize the response into a plain dictionary."""
        return {
            "success": self.success,
            "message": self.message,
            "data": self.data,
        }


class RegistrationView:
    """Builds view-ready responses for registration-related operations."""

    def render_success(self, user_dict: dict) -> ApiResponse:
        """Build a success response for a newly registered user."""
        return ApiResponse(
            success=True,
            message="User registered successfully.",
            data={"user": user_dict},
        )

    def render_error(self, error_message: str) -> ApiResponse:
        """Build an error response describing why registration failed."""
        return ApiResponse(success=False, message=error_message, data={})

    def render_console(self, response: ApiResponse) -> str:
        """Produce a human-readable console string from an ApiResponse."""
        status = "OK" if response.success else "ERROR"
        lines = [f"[{status}] {response.message}"]
        if response.data:
            for key, value in response.data.items():
                lines.append(f"  {key}: {value}")
        return "\n".join(lines)