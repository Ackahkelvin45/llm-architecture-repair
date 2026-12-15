class WebView:
    """Renders simple textual responses for generic web requests."""

    def render_success(self, message):
        return {"status": "success", "message": message}

    def render_error(self, message):
        return {"status": "error", "message": message}