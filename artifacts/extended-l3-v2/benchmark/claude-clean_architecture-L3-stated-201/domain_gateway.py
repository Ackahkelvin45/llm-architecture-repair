from domain_entities import Money


class PaymentGatewayInterface:
    """Abstract port describing an external payment processing integration.

    properties: external
    """

    def charge(self, customer_id, amount: Money) -> bool:
        raise NotImplementedError