from __future__ import annotations

from datetime import datetime, timedelta
from random import Random

from sqlalchemy import text

from backend.app.database.connection import engine


CUSTOMER_ID = 1
CC_NUM = "1234567890123456"

TOTAL_TRANSACTIONS = 100

random = Random(42)


MERCHANTS = [
    "Amazon",
    "Flipkart",
    "Walmart",
    "Myntra",
    "Swiggy",
    "Zomato",
    "Uber",
    "BookMyShow",
    "Reliance Digital",
    "BigBasket",
    "DMart",
    "Apollo Pharmacy",
    "Croma",
    "Ajio",
    "Meesho",
]


CITIES = [
    ("Hyderabad", "Telangana", 17.3850, 78.4867),
    ("Secunderabad", "Telangana", 17.4399, 78.4983),
    ("Warangal", "Telangana", 17.9784, 79.5941),
]


DEVICES = [
    "DEVICE-001",
    "DEVICE-002",
]


CATEGORIES = [
    "shopping",
    "food",
    "travel",
    "entertainment",
    "electronics",
    "grocery",
    "pharmacy",
]


TRANSACTION_SOURCES = [
    "online",
    "pos",
    "mobile",
]


def generate_transactions():

    start_time = datetime(
        2026,
        5,
        1,
        10,
        0,
        0,
    )

    transactions = []

    current_time = start_time

    for index in range(TOTAL_TRANSACTIONS):

        current_time += timedelta(
            hours=random.randint(8, 36),
            minutes=random.randint(0, 59),
        )

        merchant = random.choice(MERCHANTS)

        city, state, lat, longitude = random.choice(
            CITIES
        )

        category = random.choice(
            CATEGORIES
        )

        source = random.choice(
            TRANSACTION_SOURCES
        )

        device = random.choice(
            DEVICES
        )

        amount = round(
            random.uniform(
                100,
                2500,
            ),
            2,
        )

        transactions.append(
            {
                "customer_id": CUSTOMER_ID,
                "cc_num": CC_NUM,
                "transaction_time": current_time,
                "merchant": merchant,
                "category": category,
                "amount": amount,
                "city": city,
                "state": state,
                "lat": lat + random.uniform(
                    -0.01,
                    0.01,
                ),
                "longitude": longitude + random.uniform(
                    -0.01,
                    0.01,
                ),
                "device_identifier": device,
                "device_type": "mobile",
                "transaction_source": source,
                "is_fraud": 0,
            }
        )

    return transactions


def insert_transactions():

    transactions = generate_transactions()

    insert_query = text(
        """
        INSERT INTO transactions (
            customer_id,
            cc_num,
            transaction_time,
            merchant,
            category,
            amount,
            city,
            state,
            lat,
            longitude,
            device_identifier,
            device_type,
            transaction_source,
            is_fraud
        )
        VALUES (
            :customer_id,
            :cc_num,
            :transaction_time,
            :merchant,
            :category,
            :amount,
            :city,
            :state,
            :lat,
            :longitude,
            :device_identifier,
            :device_type,
            :transaction_source,
            :is_fraud
        )
        """
    )

    with engine.begin() as connection:

        connection.execute(
            insert_query,
            transactions,
        )

    print("=" * 70)
    print("100 TRANSACTION HISTORY CREATED")
    print("=" * 70)

    print()
    print("Customer ID       :", CUSTOMER_ID)
    print("Card Number       :", CC_NUM)
    print("Transactions Added:", len(transactions))

    print()
    print("Date Range:")
    print(
        transactions[0]["transaction_time"],
        "->",
        transactions[-1]["transaction_time"],
    )

    print()
    print("Transaction history successfully inserted.")


if __name__ == "__main__":
    insert_transactions()