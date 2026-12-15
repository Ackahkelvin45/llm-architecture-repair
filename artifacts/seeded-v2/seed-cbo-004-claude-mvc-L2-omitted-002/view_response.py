"""View layer: formats data produced by controllers into output
representations, keeping presentation concerns separate from business
logic."""
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4
from view_seedpeers import SeedPeerView0, SeedPeerView1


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

    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerModel0, p4: SeedPeerModel1, p5: SeedPeerModel2, p6: SeedPeerModel3, p7: SeedPeerModel4, p8: SeedPeerView0, p9: SeedPeerView1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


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