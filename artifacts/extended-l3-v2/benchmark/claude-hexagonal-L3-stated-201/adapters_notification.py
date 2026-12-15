from ports_output import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Non-stateful adapter that delivers notifications to the console."""

    def notify(self, order_id, message):
        print("[notification] order={} message={}".format(order_id, message))