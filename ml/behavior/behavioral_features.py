from __future__ import annotations

import numpy as np
import pandas as pd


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


def haversine_distance_km(
    lat1,
    lon1,
    lat2,
    lon2,
):
    earth_radius_km = 6371.0

    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        np.sin(delta_lat / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin(delta_lon / 2) ** 2
    )

    a = np.clip(a, 0, 1)

    c = 2 * np.arcsin(np.sqrt(a))

    return earth_radius_km * c


class BehavioralFeatureEngineering:

    @staticmethod
    def calculate(df: pd.DataFrame) -> pd.DataFrame:

        data = df.copy()

        if "amt" in data.columns and "amount" not in data.columns:
            data = data.rename(
                columns={
                    "amt": "amount"
                }
            )

        required_columns = [
            "cc_num",
            "merchant",
            "city",
            "amount",
            "lat",
            "long",
            "trans_date_trans_time",
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in data.columns
        ]

        if missing_columns:
            raise ValueError(
                "Required behavioral columns are missing: "
                + ", ".join(missing_columns)
            )

        data["cc_num"] = data["cc_num"].astype(str)

        data["merchant"] = data["merchant"].astype(str)

        data["city"] = data["city"].astype(str)

        data["amount"] = pd.to_numeric(
            data["amount"],
            errors="coerce",
        )

        data["lat"] = pd.to_numeric(
            data["lat"],
            errors="coerce",
        )

        data["long"] = pd.to_numeric(
            data["long"],
            errors="coerce",
        )

        data["transaction_time"] = pd.to_datetime(
            data["trans_date_trans_time"],
            errors="coerce",
        )

        if data["transaction_time"].isna().any():
            raise ValueError(
                "Invalid transaction timestamps found."
            )

        if data["amount"].isna().any():
            raise ValueError(
                "Invalid transaction amounts found."
            )

        data = data.sort_values(
            ["cc_num", "transaction_time"]
        ).reset_index(drop=True)

        data["transaction_frequency_1h"] = 0

        data["transaction_frequency_24h"] = 0

        data["average_transaction_amount"] = 0.0

        data["amount_deviation"] = 0.0

        data["distance_from_usual_location"] = 0.0

        data["new_merchant_indicator"] = 1

        data["new_city_indicator"] = 1

        data["new_device_indicator"] = 1

        data["time_since_previous_transaction"] = np.nan

        for customer_id, group in data.groupby(
            "cc_num",
            sort=False,
        ):

            indices = group.index

            times = group["transaction_time"]

            amounts = group["amount"]

            merchants = group["merchant"]

            cities = group["city"]

            latitudes = group["lat"]

            longitudes = group["long"]

            devices = (
                group["device_identifier"]
                if "device_identifier" in group.columns
                else pd.Series(
                    [None] * len(group),
                    index=indices,
                )
            )

            for position, index in enumerate(indices):

                current_time = times.loc[index]

                current_amount = amounts.loc[index]

                previous_mask = (
                    times < current_time
                )

                previous_transactions = group.loc[
                    previous_mask
                ]

                if previous_transactions.empty:
                    continue

                one_hour_before = (
                    current_time
                    - pd.Timedelta(hours=1)
                )

                one_day_before = (
                    current_time
                    - pd.Timedelta(hours=24)
                )

                transactions_1h = (
                    previous_transactions[
                        previous_transactions[
                            "transaction_time"
                        ] >= one_hour_before
                    ]
                )

                transactions_24h = (
                    previous_transactions[
                        previous_transactions[
                            "transaction_time"
                        ] >= one_day_before
                    ]
                )

                data.loc[
                    index,
                    "transaction_frequency_1h",
                ] = len(transactions_1h)

                data.loc[
                    index,
                    "transaction_frequency_24h",
                ] = len(transactions_24h)

                previous_amounts = (
                    previous_transactions["amount"]
                )

                average_amount = (
                    previous_amounts.mean()
                )

                data.loc[
                    index,
                    "average_transaction_amount",
                ] = average_amount

                if average_amount > 0:

                    data.loc[
                        index,
                        "amount_deviation",
                    ] = (
                        current_amount
                        - average_amount
                    ) / average_amount

                previous_transaction = (
                    previous_transactions.iloc[-1]
                )

                previous_time = (
                    previous_transaction[
                        "transaction_time"
                    ]
                )

                time_difference = (
                    current_time
                    - previous_time
                )

                data.loc[
                    index,
                    "time_since_previous_transaction",
                ] = (
                    time_difference.total_seconds()
                    / 3600
                )

                previous_merchants = set(
                    previous_transactions[
                        "merchant"
                    ]
                )

                data.loc[
                    index,
                    "new_merchant_indicator",
                ] = int(
                    merchants.loc[index]
                    not in previous_merchants
                )

                previous_cities = set(
                    previous_transactions[
                        "city"
                    ]
                )

                data.loc[
                    index,
                    "new_city_indicator",
                ] = int(
                    cities.loc[index]
                    not in previous_cities
                )

                if (
                    "device_identifier"
                    in group.columns
                    and pd.notna(devices.loc[index])
                ):

                    previous_devices = set(
                        previous_transactions[
                            "device_identifier"
                        ].dropna()
                    )

                    data.loc[
                        index,
                        "new_device_indicator",
                    ] = int(
                        devices.loc[index]
                        not in previous_devices
                    )

                previous_latitudes = pd.to_numeric(
                    previous_transactions["lat"],
                    errors="coerce",
                )

                previous_longitudes = pd.to_numeric(
                    previous_transactions["long"],
                    errors="coerce",
                )

                current_latitude = pd.to_numeric(
                    latitudes.loc[index],
                    errors="coerce",
                )

                current_longitude = pd.to_numeric(
                    longitudes.loc[index],
                    errors="coerce",
                )

                valid_locations = (
                    previous_latitudes.notna()
                    & previous_longitudes.notna()
                )

                if (
                    valid_locations.any()
                    and pd.notna(current_latitude)
                    and pd.notna(current_longitude)
                ):

                    distances = haversine_distance_km(
                        previous_latitudes[
                            valid_locations
                        ].to_numpy(),

                        previous_longitudes[
                            valid_locations
                        ].to_numpy(),

                        current_latitude,

                        current_longitude,
                    )

                    data.loc[
                        index,
                        "distance_from_usual_location",
                    ] = float(
                        np.mean(distances)
                    )

        data[
            "transaction_frequency_1h"
        ] = pd.to_numeric(
            data[
                "transaction_frequency_1h"
            ],
            errors="coerce",
        ).fillna(0)

        data[
            "transaction_frequency_24h"
        ] = pd.to_numeric(
            data[
                "transaction_frequency_24h"
            ],
            errors="coerce",
        ).fillna(0)

        data[
            "average_transaction_amount"
        ] = pd.to_numeric(
            data[
                "average_transaction_amount"
            ],
            errors="coerce",
        ).fillna(0)

        data[
            "amount_deviation"
        ] = pd.to_numeric(
            data[
                "amount_deviation"
            ],
            errors="coerce",
        ).fillna(0)

        data[
            "distance_from_usual_location"
        ] = pd.to_numeric(
            data[
                "distance_from_usual_location"
            ],
            errors="coerce",
        ).fillna(0)

        data[
            "time_since_previous_transaction"
        ] = pd.to_numeric(
            data[
                "time_since_previous_transaction"
            ],
            errors="coerce",
        ).fillna(0)

        data[
            "new_merchant_indicator"
        ] = data[
            "new_merchant_indicator"
        ].astype(int)

        data[
            "new_city_indicator"
        ] = data[
            "new_city_indicator"
        ].astype(int)

        data[
            "new_device_indicator"
        ] = data[
            "new_device_indicator"
        ].astype(int)

        return data


def generate_behavioral_features(
    df: pd.DataFrame,
) -> pd.DataFrame:

    result = (
        BehavioralFeatureEngineering.calculate(df)
    )

    return result[
        BEHAVIORAL_FEATURES
    ]