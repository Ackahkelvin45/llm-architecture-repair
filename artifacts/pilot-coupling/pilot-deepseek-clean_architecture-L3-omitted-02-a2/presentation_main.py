"""Entry point that exercises the wired feature end to end."""

from presentation_dto import PlaceOrderRequest
from application_wiring import build_controller
from infrastructure_config import AppConfig
from infrastructure_logger import ConsoleLogger


def main() -> None:
    """Run a small demonstration of the order placement flow."""
    config = AppConfig(tax_rate=0.2, bulk_threshold=10)
    logger = ConsoleLogger()
    controller = build_controller(config, logger)

    sample = PlaceOrderRequest(
        customer_id="cust-001",
        sku="WIDGET-42",
        quantity=12,
        unit_price=5.0,
    )
    response = controller.place_order(sample)
    logger.info(f"response: {response.to_dict()}")

    invalid = PlaceOrderRequest(
        customer_id="",
        sku="WIDGET-42",
        quantity=1,
        unit_price=5.0,
    )
    rejected = controller.place_order(invalid)
    logger.error(f"rejected: {rejected.to_dict()}")


if __name__ == "__main__":
    main()