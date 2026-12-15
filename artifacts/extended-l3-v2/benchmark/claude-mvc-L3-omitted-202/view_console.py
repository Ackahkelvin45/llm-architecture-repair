"""Console-based view rendering of domain results."""


class ConsoleView:
    """Renders domain results as human-readable console strings."""

    def render_user(self, user):
        text = f"User #{user.user_id}: {user.username} <{user.email}>"
        print(text)
        return text

    def render_order(self, order):
        lines = [f"Order #{order.order_id} for {order.user.username} [{order.status}]"]
        for item in order.items:
            lines.append(f"  - {item.product.name} x{item.quantity} = {item.subtotal:.2f}")
        lines.append(f"Total: {order.total:.2f}")
        text = "\n".join(lines)
        print(text)
        return text

    def render_orders(self, orders):
        texts = [self.render_order(o) for o in orders]
        return "\n\n".join(texts)

    def render_error(self, message):
        text = f"ERROR: {message}"
        print(text)
        return text