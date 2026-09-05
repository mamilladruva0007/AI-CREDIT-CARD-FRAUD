from __future__ import annotations

import os
from datetime import datetime

import mysql.connector
from dotenv import load_dotenv


load_dotenv()


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def get_average_transaction_amount(
    user_id: int,
    transaction_time: datetime,
) -> dict:

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT
                COALESCE(AVG(amount), 0),
                COUNT(*)
            FROM transactions
            WHERE user_id = %s
              AND transaction_time < %s
            """,
            (
                user_id,
                transaction_time,
            ),
        )

        result = cursor.fetchone()

        average_amount = float(
            result[0] or 0
        )

        historical_transaction_count = int(
            result[1] or 0
        )

        is_new_customer = (
            historical_transaction_count == 0
        )

        return {
            "user_id": user_id,
            "average_transaction_amount": round(
                average_amount,
                2,
            ),
            "historical_transaction_count": (
                historical_transaction_count
            ),
            "is_new_customer": int(
                is_new_customer
            ),
        }

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":

    result = get_average_transaction_amount(
        user_id=1,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("Average Customer Transaction Amount")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("=" * 60)