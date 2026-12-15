"""Runnable entry point demonstrating the wired-up registration flow."""

from infrastructure_composition_root import build_registration_controller


def main() -> None:
    """Run a couple of sample registration requests through the stack."""
    controller = build_registration_controller()

    ok_status, ok_body = controller.post_register(
        {
            "email": "alice@example.com",
            "password": "correcthorse",
            "display_name": "Alice",
        }
    )
    print(ok_status, ok_body)

    dup_status, dup_body = controller.post_register(
        {
            "email": "alice@example.com",
            "password": "correcthorse",
            "display_name": "Alice Again",
        }
    )
    print(dup_status, dup_body)


if __name__ == "__main__":
    main()