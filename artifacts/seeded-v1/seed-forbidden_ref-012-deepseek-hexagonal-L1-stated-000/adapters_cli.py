"""Inbound adapter exposing the service over a tiny command runner.

Part of the 'adapters' role. It depends on core and ports only.
"""

from core_order import OrderError


class OrderConsoleAdapter:
    """Inbound adapter translating simple commands into service calls."""

    def __init__(self, service) -> None:
        """Store the application service instance to drive."""
        self._service = service

    def run(self, command: str) -> dict:
        """Execute a textual command and return a structured result."""
        try:
            if command.startswith("place"):
                _, email, spec = command.split(" ", 2)
                items = self._parse_items(spec)
                return {"ok": True, "order": self._service.place_order(email, items)}
            if command.startswith("show"):
                _, order_id = command.split(" ", 1)
                return {"ok": True, "order": self._service.get_order(order_id)}
            if command.startswith("count"):
                return {"ok": True, "count": self._service.count_orders()}
            return {"ok": False, "error": f"unknown command: {command}"}
        except OrderError as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def _parse_items(spec: str) -> list:
        """Parse 'SKU:qty,SKU:qty' into a list of tuples."""
        items = []
        for chunk in spec.split(","):
            sku, quantity = chunk.split(":")
            items.append((sku.strip(), int(quantity)))
        return items