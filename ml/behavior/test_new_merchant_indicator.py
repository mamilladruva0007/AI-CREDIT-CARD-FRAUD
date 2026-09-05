from datetime import datetime

from ml.behavior.new_merchant_indicator import (
    get_new_merchant_indicator,
)


if __name__ == "__main__":

    result = get_new_merchant_indicator(
        customer_id=1,
        merchant="Netflix",
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    
    print("New Merchant Indicator Test")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")