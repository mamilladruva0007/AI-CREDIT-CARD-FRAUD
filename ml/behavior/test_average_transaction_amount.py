from __future__ import annotations

from datetime import datetime

from ml.behavior.average_transaction_amount import (
    get_average_transaction_amount,
)


def main():
    customer_id = 1
    transaction_time = datetime.now()

    result = get_average_transaction_amount(
        customer_id=customer_id,
        transaction_time=transaction_time,
    )

    print("=" * 60)
    print("Average Transaction Amount Test")
    print("=" * 60)

    print(f"Customer ID              : {customer_id}")
    print(f"Transaction Time         : {transaction_time}")
    print(
        f"Average Transaction      : "
        f"{result['average_transaction_amount']:.2f}"
    )
    print(
        f"Historical Transactions  : "
        f"{result['historical_transaction_count']}"
    )
    print(
        f"Is New Customer          : "
        f"{result['is_new_customer']}"
    )

    print("=" * 60)


if __name__ == "__main__":
    main()