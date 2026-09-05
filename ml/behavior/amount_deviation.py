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


def get_amount_deviation(
    user_id: int,
    transaction_amount: float,
    transaction_time: datetime,
) -> dict:

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT
                AVG(amount),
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

        average_amount = result[0]
        transaction_count = result[1]

        if (
            average_amount is None
            or transaction_count == 0
        ):
            return {
                "current_transaction_amount": round(
                    float(transaction_amount),
                    2,
                ),
                "average_transaction_amount": 0.0,
                "amount_deviation": 0.0,
                "amount_deviation_ratio": 0.0,
                "is_new_customer": 1,
            }

        average_amount = float(
            average_amount
        )

        transaction_amount = float(
            transaction_amount
        )

        deviation = (
            transaction_amount
            - average_amount
        )

        deviation_ratio = (
            deviation / average_amount
            if average_amount > 0
            else 0.0
        )

        return {
            "current_transaction_amount": round(
                transaction_amount,
                2,
            ),
            "average_transaction_amount": round(
                average_amount,
                2,
            ),
            "amount_deviation": round(
                deviation,
                2,
            ),
            "amount_deviation_ratio": round(
                deviation_ratio,
                4,
            ),
            "is_new_customer": 0,
        }

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":

    result = get_amount_deviation(
        user_id=1,
        transaction_amount=1499.00,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("Amount Deviation Analysis")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("=" * 60)