from __future__ import annotations

from datetime import datetime

import pandas as pd

from ml.behavior.transaction_frequency import (
    get_transaction_frequency,
)

from ml.behavior.average_transaction_amount import (
    get_average_transaction_amount,
)

from ml.behavior.amount_deviation import (
    get_amount_deviation,
)

from ml.behavior.distance_from_usual_location import (
    get_distance_from_usual_location,
)

from ml.behavior.new_merchant_indicator import (
    get_new_merchant_indicator,
)

from ml.behavior.new_city_indicator import (
    get_new_city_indicator,
)

from ml.behavior.new_device_indicator import (
    get_new_device_indicator,
)

from ml.behavior.time_since_previous_transaction import (
    get_time_since_previous_transaction,
)


BEHAVIORAL_FEATURES = [
    "transaction_frequency_1h",
    "transaction_frequency_24h",
    "average_transaction_amount",
    "amount_deviation",
    "distance_from_usual_location",
    "new_merchant_indicator",
    "new_city_indicator",
    "new_device_indicator",
    "time_since_previous_transaction",
]


def get_behavioral_feature_vector(
    user_id: int,
    transaction_time: datetime,
    amount: float,
    merchant: str,
    city: str,
    state: str,
    device_identifier: str | None,
    lat: float | None,
    longitude: float | None,
) -> dict:

    frequency = get_transaction_frequency(
        user_id=user_id,
        transaction_time=transaction_time,
    )

    average_amount = get_average_transaction_amount(
        user_id=user_id,
        transaction_time=transaction_time,
    )

    deviation = get_amount_deviation(
        user_id=user_id,
        transaction_amount=amount,
        transaction_time=transaction_time,
    )

    if lat is None or longitude is None:

        distance = {
            "distance_from_usual_location": 0.0,
        }

    else:

        distance = get_distance_from_usual_location(
            user_id=user_id,
            transaction_lat=lat,
            transaction_long=longitude,
        )

    merchant_result = get_new_merchant_indicator(
        user_id=user_id,
        merchant=merchant,
        transaction_time=transaction_time,
    )

    city_result = get_new_city_indicator(
        user_id=user_id,
        city=city,
        transaction_time=transaction_time,
    )

    device_result = get_new_device_indicator(
        user_id=user_id,
        device_identifier=device_identifier,
        transaction_time=transaction_time,
    )

    previous_transaction = (
        get_time_since_previous_transaction(
            user_id=user_id,
            transaction_time=transaction_time,
        )
    )

    feature_vector = {
        "transaction_frequency_1h": (
            frequency[
                "transaction_frequency_1h"
            ]
        ),

        "transaction_frequency_24h": (
            frequency[
                "transaction_frequency_24h"
            ]
        ),

        "average_transaction_amount": (
            average_amount[
                "average_transaction_amount"
            ]
        ),

        "amount_deviation": (
            deviation[
                "amount_deviation"
            ]
        ),

        "distance_from_usual_location": (
            distance[
                "distance_from_usual_location"
            ]
        ),

        "new_merchant_indicator": (
            merchant_result[
                "new_merchant_indicator"
            ]
        ),

        "new_city_indicator": (
            city_result[
                "new_city_indicator"
            ]
        ),

        "new_device_indicator": (
            device_result[
                "new_device_indicator"
            ]
        ),

        "time_since_previous_transaction": (
            previous_transaction[
                "time_since_previous_transaction"
            ]
        ),
    }

    return feature_vector


def behavioral_feature_dataframe(
    user_id: int,
    transaction_time: datetime,
    amount: float,
    merchant: str,
    city: str,
    state: str,
    device_identifier: str | None,
    lat: float | None,
    longitude: float | None,
) -> pd.DataFrame:

    feature_vector = (
        get_behavioral_feature_vector(
            user_id=user_id,
            transaction_time=transaction_time,
            amount=amount,
            merchant=merchant,
            city=city,
            state=state,
            device_identifier=device_identifier,
            lat=lat,
            longitude=longitude,
        )
    )

    return pd.DataFrame(
        [feature_vector],
        columns=BEHAVIORAL_FEATURES,
    )