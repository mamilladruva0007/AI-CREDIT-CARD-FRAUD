from datetime import datetime

from ml.behavior.time_since_previous_transaction import (
    get_time_since_previous_transaction,
)


if __name__ == "__main__":

    result = get_time_since_previous_transaction(
        customer_id=1,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("Time Since Previous Transaction Test")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")