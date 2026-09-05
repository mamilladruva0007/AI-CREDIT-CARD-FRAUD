from __future__ import annotations

import os
from datetime import datetime, timedelta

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


def get_transaction_frequency(
    user_id: int,
    transaction_time: datetime,
) -> dict:

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        one_hour_before = (
            transaction_time
            - timedelta(hours=1)
        )

        one_day_before = (
            transaction_time
            - timedelta(hours=24)
        )

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM transactions
            WHERE user_id = %s
              AND transaction_time >= %s
              AND transaction_time < %s
            """,
            (
                user_id,
                one_hour_before,
                transaction_time,
            ),
        )

        transactions_last_1h = (
            cursor.fetchone()[0]
        )

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM transactions
            WHERE user_id = %s
              AND transaction_time >= %s
              AND transaction_time < %s
            """,
            (
                user_id,
                one_day_before,
                transaction_time,
            ),
        )

        transactions_last_24h = (
            cursor.fetchone()[0]
        )

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM transactions
            WHERE user_id = %s
              AND transaction_time < %s
            """,
            (
                user_id,
                transaction_time,
            ),
        )

        total_transactions = (
            cursor.fetchone()[0]
        )

        is_new_customer = (
            total_transactions == 0
        )

        return {
            "transaction_frequency_1h": (
                transactions_last_1h
            ),
            "transaction_frequency_24h": (
                transactions_last_24h
            ),
            "transactions_last_1h": (
                transactions_last_1h
            ),
            "transactions_last_24h": (
                transactions_last_24h
            ),
            "is_new_customer": int(
                is_new_customer
            ),
        }

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":

    result = get_transaction_frequency(
        user_id=1,
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("Transaction Frequency")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")