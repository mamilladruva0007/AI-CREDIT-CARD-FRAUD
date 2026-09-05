from __future__ import annotations

from datetime import datetime

from ml.behavior.transactions_last_24h import (
    get_transactions_last_24h,
)


def main():
    result = get_transactions_last_24h(
        customer_id=1,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("Transactions Last 24 Hours Test")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("=" * 60)


if __name__ == "__main__":
    main()