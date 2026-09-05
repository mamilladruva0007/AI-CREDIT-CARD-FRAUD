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


def get_new_merchant_indicator(
    user_id: int,
    merchant: str,
    transaction_time: datetime,
) -> dict:

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM transactions
            WHERE user_id = %s
              AND merchant = %s
              AND transaction_time < %s
            """,
            (
                user_id,
                merchant,
                transaction_time,
            ),
        )

        previous_merchant_count = (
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

        previous_transaction_count = (
            cursor.fetchone()[0]
        )

        is_new_customer = (
            previous_transaction_count == 0
        )

        is_new_merchant = (
            previous_merchant_count == 0
            and not is_new_customer
        )

        return {
            "new_merchant_indicator": int(
                is_new_merchant
            ),
            "previous_merchant_transactions": (
                previous_merchant_count
            ),
            "is_new_customer": int(
                is_new_customer
            ),
        }

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":

    result = get_new_merchant_indicator(
        user_id=1,
        merchant="Amazon",
        transaction_time=datetime.now(),
    )

    print("=" * 60)
    print("New Merchant Indicator")
    print("=" * 60)

    for key, value in result.items():
        print(f"{key}: {value}")