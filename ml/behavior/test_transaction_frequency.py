from datetime import datetime

from ml.behavior.transaction_frequency import (
    get_transaction_frequency,
)


if __name__ == "__main__":

    result = get_transaction_frequency(
        customer_id=1,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("TRANSACTION FREQUENCY TEST")
    print("=" * 60)

    print(
        "Transactions Last 1 Hour :",
        result["transactions_last_1h"],
    )

    print(
        "Transactions Last 24 Hours:",
        result["transactions_last_24h"],
    )

    print(
        "Is New Customer          :",
        result["is_new_customer"],
    )

    print("=" * 60)