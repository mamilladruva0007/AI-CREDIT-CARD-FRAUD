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


def get_time_since_previous_transaction(
    user_id: int,
    transaction_time: datetime,
) -> dict:

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT transaction_time
            FROM transactions
            WHERE user_id = %s
              AND transaction_time < %s
            ORDER BY transaction_time DESC
            LIMIT 1
            """,
            (
                user_id,
                transaction_time,
            ),
        )

        result = cursor.fetchone()

        if result is None:

            return {
                "time_since_previous_transaction": None,
                "time_since_previous_transaction_minutes": None,
                "time_since_previous_transaction_hours": None,
                "has_previous_transaction": 0,
                "is_new_customer": 1,
            }

        previous_transaction_time = result[0]

        time_difference = (
            transaction_time
            - previous_transaction_time
        )

        total_seconds = (
            time_difference.total_seconds()
        )

        minutes = total_seconds / 60
        hours = total_seconds / 3600

        return {
            "time_since_previous_transaction": (
                total_seconds
            ),
            "time_since_previous_transaction_minutes": (
                round(minutes, 4)
            ),
            "time_since_previous_transaction_hours": (
                round(hours, 4)
            ),
            "has_previous_transaction": 1,
            "is_new_customer": 0,
        }

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":

    result = get_time_since_previous_transaction(
        user_id=1,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("Time Since Previous Transaction")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")