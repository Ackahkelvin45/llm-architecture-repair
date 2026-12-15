"""Console-oriented view classes that turn model data into human-readable text."""


class ConsoleView:
    """Renders successful results as plain text intended for stdout/logs."""

    def render_user(self, user):
        """Return a text representation of a user."""
        return f"[OK] User #{user.user_id} '{user.username}' registered with balance {user.balance:.2f}"

    def render_order(self, order):
        """Return a text representation of a confirmed order."""
        lines = [f"[OK] Order #{order.order_id} for user {order.user_id} - status: {order.status}"]
        for item in order.items:
            lines.append(
                f"    product {item.product_id} x{item.quantity} @ {item.unit_price:.2f} = {item.subtotal:.2f}"
            )
        lines.append(f"    TOTAL: {order.total:.2f}")
        return "\n".join(lines)


class ErrorView:
    """Renders domain errors as plain text messages."""

    def render_error(self, error):
        """Return a text representation of an exception."""
        return f"[ERROR] {type(error).__name__}: {error}"