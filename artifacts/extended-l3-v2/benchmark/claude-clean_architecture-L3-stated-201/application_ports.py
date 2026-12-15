class NotificationPort:
    """Application-level port for dispatching order related notifications.

    Concrete implementations are supplied by the infrastructure layer.
    """

    def notify_order_placed(self, customer_id, order_id) -> None:
        raise NotImplementedError