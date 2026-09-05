from __future__ import annotations

from datetime import datetime

from ml.behavior.transactions_last_1h import (
    get_transactions_last_1h,
)


def main():
    result = get_transactions_last_1h(
        customer_id=1,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("Transactions Last 1 Hour Test")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("=" * 60)


if __name__ == "__main__":
    main()
    