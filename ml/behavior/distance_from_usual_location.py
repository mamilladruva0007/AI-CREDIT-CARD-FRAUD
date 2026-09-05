from __future__ import annotations

import math
import os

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


def haversine_distance_km(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:

    earth_radius_km = 6371.0

    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)

    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    delta_lat = lat2_rad - lat1_rad
    delta_lon = lon2_rad - lon1_rad

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad)
        * math.cos(lat2_rad)
        * math.sin(delta_lon / 2) ** 2
    )

    a = min(1.0, max(0.0, a))

    c = 2 * math.asin(math.sqrt(a))

    return earth_radius_km * c


def get_distance_from_usual_location(
    user_id: int,
    transaction_lat: float,
    transaction_long: float,
) -> dict:

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT
                lat,
                longitude,
                city,
                state
            FROM transactions
            WHERE user_id = %s
              AND lat IS NOT NULL
              AND longitude IS NOT NULL
            ORDER BY transaction_time DESC
            LIMIT 1
            """,
            (user_id,),
        )

        previous_transaction = cursor.fetchone()

        if previous_transaction is None:

            return {
                "distance_from_usual_location": 0.0,
                "has_usual_location": 0,
                "usual_city": None,
                "usual_state": None,
            }

        usual_lat = previous_transaction["lat"]
        usual_long = previous_transaction["longitude"]

        if usual_lat is None or usual_long is None:

            return {
                "distance_from_usual_location": 0.0,
                "has_usual_location": 0,
                "usual_city": previous_transaction["city"],
                "usual_state": previous_transaction["state"],
            }

        distance = haversine_distance_km(
            float(usual_lat),
            float(usual_long),
            float(transaction_lat),
            float(transaction_long),
        )

        return {
            "distance_from_usual_location": round(
                distance,
                4,
            ),
            "has_usual_location": 1,
            "usual_city": previous_transaction["city"],
            "usual_state": previous_transaction["state"],
        }

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":

    print("=" * 60)
    print("Distance From Usual Location")
    print("=" * 60)

    result = get_distance_from_usual_location(
        user_id=1,
        transaction_lat=19.0760,
        transaction_long=72.8777,
    )

    print()

    for key, value in result.items():
        print(f"{key}: {value}")