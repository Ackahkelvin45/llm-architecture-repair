"""View responsible for rendering response payloads as human-readable text."""


class ConsoleView:
    """Formats a response dictionary into a printable console string."""

    def render(self, payload):
        if payload.get("status") == "ok":
            fields = ", ".join(
                f"{key}={value}" for key, value in payload.items() if key != "status"
            )
            return f"[OK] {fields}"
        return f"[ERROR] {payload.get('message', 'unknown error')}"