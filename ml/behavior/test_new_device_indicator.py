from datetime import datetime

from ml.behavior.new_device_indicator import (
    get_new_device_indicator,
)


if __name__ == "__main__":

    result = get_new_device_indicator(
        customer_id=1,
        device_identifier="DEVICE-001",
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("New Device Indicator Test")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")