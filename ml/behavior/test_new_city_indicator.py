from datetime import datetime

from ml.behavior.new_city_indicator import (
    get_new_city_indicator,
)


if __name__ == "__main__":

    result = get_new_city_indicator(
        customer_id=1,
        city="Mumbai",
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("New City Indicator Test")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")