"""Outbound adapters for discount calculation and notification."""

from ports_interface import DiscountGatewayPort, NotificationPort


class PercentageDiscountGateway(DiscountGatewayPort):
    """Grants a flat percentage discount to a configured customer tier."""

    def __init__(self, percent: float = 10.0, vip_customers: set | None = None) -> None:
        self._percent = percent
        self._vip = vip_customers or {"cust-vip"}

    def apply_discount(self, customer_id: str, total: float) -> float:
        """Apply the discount only to members of the VIP set."""
        if customer_id in self._vip:
            return round(total * (1 - self._percent / 100), 2)
        return round(total, 2)


class ConsoleNotificationAdapter(NotificationPort):
    """Prints a confirmation message to standard output."""

    def order_placed(self, customer_id: str, order_id: str) -> None:
        """Emit the confirmation line for the given order."""
        print(f"[notify] customer={customer_id} order={order_id} confirmed")