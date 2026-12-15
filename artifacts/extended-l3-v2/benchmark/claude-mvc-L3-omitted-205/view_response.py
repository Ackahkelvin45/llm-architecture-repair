class ViewResponse:
    """Represents a normalized response envelope returned by all views."""

    def __init__(self, success, data=None, error=None):
        self.success = success
        self.data = data
        self.error = error

    def to_dict(self):
        return {"success": self.success, "data": self.data, "error": self.error}


class BaseView:
    """Base class providing shared error-rendering behaviour for concrete views."""

    def render_error(self, exc: Exception):
        return ViewResponse(False, data=None, error=str(exc)).to_dict()