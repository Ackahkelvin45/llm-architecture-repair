"""View layer that renders controller responses for clients."""


class OrderView:
    """Formats controller responses into human-readable text."""

    def render(self, response):
        """Render a single controller response dictionary."""
        status = response.get("status")
        if "error" in response:
            return "HTTP {0} - ERROR: {1}".format(status, response["error"])
        return "HTTP {0} - {1}".format(status, self._render_body(response["body"]))

    def _render_body(self, body):
        """Render the body of a successful response."""
        lines = [
            "Order {0} [{1}] for {2}".format(
                body["order_id"], body["status"], body["customer_email"]
            )
        ]
        for item in body["items"]:
            lines.append(
                "  - {0} x{1} @ {2}".format(
                    item["sku"], item["quantity"], item["unit_price"]
                )
            )
        lines.append("  Total: {0}".format(body["total"]))
        return "\n".join(lines)