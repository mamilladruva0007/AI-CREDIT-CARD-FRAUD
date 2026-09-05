from datetime import datetime

from ml.behavior.behavioral_feature_vector import (
    get_behavioral_feature_vector,
)


def main():
    print("=" * 60)
    print("Behavioral Feature Vector Test")
    print("=" * 60)

    result = get_behavioral_feature_vector(
        customer_id=1,
        transaction_time=datetime.now(),
        amount=2500.00,
        merchant="Test Merchant",
        city="Hyderabad",
        state="Telangana",
        device_identifier="TEST-DEVICE-001",
        lat=17.385044,
        longitude=78.486671,
    )

    print()

    for key, value in result.items():
        print(f"{key}: {value}")

    print()
    print("=" * 60)
    print(f"Feature Count: {len(result)}")
    print("=" * 60)


if __name__ == "__main__":
    main()