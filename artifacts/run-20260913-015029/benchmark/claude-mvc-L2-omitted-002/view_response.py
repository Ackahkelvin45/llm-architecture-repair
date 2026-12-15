"""View layer: formats data produced by controllers into output
representations, keeping presentation concerns separate from business
logic."""


class ResponseView:
    """Formats structured (dict-like) responses for callers of the API.

    This view does not know anything about business rules; it only
    knows how to shape success/error payloads consistently.
    """

    @staticmethod
    def success(data: dict, message: str = "OK") -> dict:
        return {
            "status": "success",
            "message": message,
            "data": data,
        }

    @staticmethod
    def error(message: str) -> dict:
        return {
            "status": "error",
            "message": message,
            "data": None,
        }


class ConsoleView:
    """Renders response payloads to the console for a CLI-style frontend.

    Demonstrates that multiple views can consume the same controller
    output without the controller knowing about presentation details.
    """

    def render(self, response: dict) -> None:
        status = response.get("status", "unknown").upper()
        message = response.get("message", "")
        data = response.get("data")
        print(f"[{status}] {message}")
        if data is not None:
            print(f"    -> {data}")