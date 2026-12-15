"""Entry point wiring everything together and exercising the feature."""

from __future__ import annotations

from infrastructure_composition import build_controller
from presentation_cli import CliController
from infrastructure_composition import build_service


def main() -> int:
    """Run a small demonstration of order placement end to end."""
    controller = build_controller()

    response = controller.post_order(
        {
            "customer_id": "cust-1",
            "lines": [
                {"sku": "SKU-APPLE", "quantity": 3, "unit_price": 0},
                {"sku": "SKU-BREAD", "quantity": 1, "unit_price": 0},
            ],
            "discount_code": "SAVE10",
        }
    )
    print(response)

    bad = controller.post_order(
        {"customer_id": "cust-404", "lines": [{"sku": "SKU-APPLE", "quantity": 1}]}
    )
    print(bad)

    cli = CliController(build_service())
    return cli.place_order(
        ["place-order", "cust-2", "SKU-CHEESE:2:0", "SKU-APPLE:1:0"]
    )


if __name__ == "__main__":
    raise SystemExit(main())