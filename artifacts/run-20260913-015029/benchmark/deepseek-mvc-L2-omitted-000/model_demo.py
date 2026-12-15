"""Small runnable demonstration of the order placement feature."""

from controller_wiring import build_controller


def main() -> None:
    """Place an order through the controller and print the response."""
    controller = build_controller()

    response = controller.place_order(
        {
            "customer": "ada@example.com",
            "lines": [
                {"product_id": "sku-1", "quantity": 2, "unit_price": 19.99},
                {"product_id": "sku-2", "quantity": 1, "unit_price": 5.00},
            ],
        }
    )
    print("place_order ->", response)

    order_id = response["body"]["order_id"]
    print("get_order   ->", controller.get_order(order_id))
    print("missing     ->", controller.get_order("does-not-exist"))


if __name__ == "__main__":
    main()