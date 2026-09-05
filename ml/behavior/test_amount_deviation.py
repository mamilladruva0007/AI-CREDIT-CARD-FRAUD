from __future__ import annotations

from datetime import datetime

from ml.behavior.amount_deviation import get_amount_deviation


def main():
    result = get_amount_deviation(
        customer_id=1,
        transaction_amount=1499.00,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("Amount Deviation Test")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("=" * 60)


if __name__ == "__main__":
    main()