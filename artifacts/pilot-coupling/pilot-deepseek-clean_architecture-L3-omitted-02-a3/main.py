"""Entry point demonstrating the wired Clean Architecture order feature."""
from __future__ import annotations

from pprint import pprint

from wiring_composition import build_router


def main() -> None:
    """Run a few sample requests through the fully composed system."""
    router, log = build_router()

    created = router.dispatch(
        "POST",
        "/orders",
        {
            "customer_id": "cust-1",
            "sku": "WIDGET-9",
            "quantity": 3,
            "unit_price": 19.99,
        },
    )
    print("create:")
    pprint(created)

    order_id = created["body"]["order_id"]

    print("fetch:")
    pprint(router.dispatch("GET", "/orders", {"order_id": order_id}))

    print("list:")
    pprint(router.dispatch("GET", "/customers", {"customer_id": "cust-1"}))

    print("duplicate rejected:")
    pprint(
        router.dispatch(
            "POST",
            "/orders",
            {
                "customer_id": "cust-1",
                "sku": "WIDGET-9",
                "quantity": 3,
                "unit_price": 19.99,
            },
        )
    )

    print("recorded events:")
    pprint(log.entries())


if __name__ == "__main__":
    main()