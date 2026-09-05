from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from river import anomaly
from river import preprocessing

from backend.app.database.connection import engine


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "river_anomaly.pkl"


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


GROUP_COLUMNS = [
    "user_id",
    "cc_num",
]


EARTH_RADIUS_KM = 6371.0


def haversine_distance_km(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:

    lat1 = np.radians(float(lat1))
    lon1 = np.radians(float(lon1))

    lat2 = np.radians(float(lat2))
    lon2 = np.radians(float(lon2))

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        np.sin(delta_lat / 2.0) ** 2
        +
        np.cos(lat1)
        * np.cos(lat2)
        * np.sin(delta_lon / 2.0) ** 2
    )

    a = np.clip(
        a,
        0.0,
        1.0,
    )

    c = 2.0 * np.arcsin(
        np.sqrt(a)
    )

    return float(
        EARTH_RADIUS_KM * c
    )


def load_transactions() -> pd.DataFrame:

    query = """
        SELECT
            user_id,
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
        FROM transactions
        WHERE user_id IS NOT NULL
          AND cc_num IS NOT NULL
          AND transaction_time IS NOT NULL
        ORDER BY
            user_id,
            cc_num,
            transaction_time
    """

    print("=" * 60)
    print("LOADING TRANSACTION HISTORY FROM SQL")
    print("=" * 60)

    df = pd.read_sql(
        query,
        engine,
    )

    if df.empty:
        raise ValueError(
            "No transaction history found in the database."
        )

    df["transaction_time"] = pd.to_datetime(
        df["transaction_time"],
        errors="coerce",
    )

    df["user_id"] = pd.to_numeric(
        df["user_id"],
        errors="coerce",
    )

    df["cc_num"] = (
        df["cc_num"]
        .astype(str)
        .str.strip()
    )

    df = df.dropna(
        subset=[
            "user_id",
            "cc_num",
            "transaction_time",
        ]
    )

    df["user_id"] = (
        df["user_id"]
        .astype(int)
    )

    df = df.sort_values(
        GROUP_COLUMNS
        + ["transaction_time"]
    ).reset_index(
        drop=True
    )

    print()
    print(
        "SQL Transaction Shape :",
        df.shape,
    )

    print(
        "Unique Users          :",
        df["user_id"].nunique(),
    )

    print(
        "Unique Cards          :",
        df["cc_num"].nunique(),
    )

    print(
        "Unique User + Card    :",
        df[
            GROUP_COLUMNS
        ]
        .drop_duplicates()
        .shape[0],
    )

    return df


def calculate_behavioral_features(
    df: pd.DataFrame,
) -> pd.DataFrame:

    data = df.copy()

    data["transaction_time"] = pd.to_datetime(
        data["transaction_time"],
        errors="coerce",
    )

    data["user_id"] = pd.to_numeric(
        data["user_id"],
        errors="coerce",
    )

    data["cc_num"] = (
        data["cc_num"]
        .astype(str)
        .str.strip()
    )

    data = data.dropna(
        subset=[
            "user_id",
            "cc_num",
            "transaction_time",
        ]
    )

    data["user_id"] = (
        data["user_id"]
        .astype(int)
    )

    data = data.sort_values(
        GROUP_COLUMNS
        + ["transaction_time"]
    ).reset_index(
        drop=True
    )

    print()
    print("=" * 60)
    print("CALCULATING USER + CARD BEHAVIORAL FEATURES")
    print("=" * 60)

    for feature in BEHAVIORAL_FEATURES:

        if feature in [
            "new_merchant_indicator",
            "new_city_indicator",
            "new_device_indicator",
        ]:

            data[feature] = 1.0

        else:

            data[feature] = 0.0

    grouped = data.groupby(
        GROUP_COLUMNS,
        sort=False,
    )

    total_groups = (
        data[
            GROUP_COLUMNS
        ]
        .drop_duplicates()
        .shape[0]
    )

    print()
    print(
        "User + Card Behavioral Groups :",
        total_groups,
    )

    print()
    print(
        "Calculating transaction frequency..."
    )

    for (
        user_id,
        cc_num,
    ), group in grouped:

        indices = group.index

        transaction_times = (
            group[
                "transaction_time"
            ]
            .tolist()
        )

        for position, index in enumerate(
            indices
        ):

            current_time = (
                transaction_times[
                    position
                ]
            )

            previous_times = [
                previous_time
                for previous_position, previous_time
                in enumerate(transaction_times)
                if previous_position < position
                and previous_time < current_time
            ]

            one_hour_before = (
                current_time
                - pd.Timedelta(
                    hours=1
                )
            )

            twenty_four_hours_before = (
                current_time
                - pd.Timedelta(
                    hours=24
                )
            )

            transactions_1h = [
                previous_time
                for previous_time in previous_times
                if (
                    previous_time
                    >= one_hour_before
                )
            ]

            transactions_24h = [
                previous_time
                for previous_time in previous_times
                if (
                    previous_time
                    >= twenty_four_hours_before
                )
            ]

            data.loc[
                index,
                "transaction_frequency_1h",
            ] = float(
                len(
                    transactions_1h
                )
            )

            data.loc[
                index,
                "transaction_frequency_24h",
            ] = float(
                len(
                    transactions_24h
                )
            )

    print(
        "Calculating amount features..."
    )

    for (
        user_id,
        cc_num,
    ), group in grouped:

        indices = group.index

        amounts = pd.to_numeric(
            group["amount"],
            errors="coerce",
        ).fillna(0.0)

        amount_values = (
            amounts.tolist()
        )

        for position, index in enumerate(
            indices
        ):

            current_time = (
                group[
                    "transaction_time"
                ].iloc[
                    position
                ]
            )

            previous_amounts = [
                amount_values[
                    previous_position
                ]
                for previous_position in range(
                    position
                )
                if (
                    group[
                        "transaction_time"
                    ].iloc[
                        previous_position
                    ]
                    < current_time
                )
            ]

            current_amount = float(
                amount_values[
                    position
                ]
            )

            if previous_amounts:

                average_amount = (
                    sum(
                        previous_amounts
                    )
                    / len(
                        previous_amounts
                    )
                )

            else:

                average_amount = (
                    current_amount
                )

            data.loc[
                index,
                "average_transaction_amount",
            ] = float(
                average_amount
            )

            data.loc[
                index,
                "amount_deviation",
            ] = abs(
                current_amount
                - average_amount
            )

    print(
        "Calculating Haversine distance features..."
    )

    for (
        user_id,
        cc_num,
    ), group in grouped:

        indices = group.index

        latitudes = pd.to_numeric(
            group["lat"],
            errors="coerce",
        )

        longitudes = pd.to_numeric(
            group["longitude"],
            errors="coerce",
        )

        for position, index in enumerate(
            indices
        ):

            current_time = (
                group[
                    "transaction_time"
                ].iloc[
                    position
                ]
            )

            current_lat = (
                latitudes.iloc[
                    position
                ]
            )

            current_longitude = (
                longitudes.iloc[
                    position
                ]
            )

            if (
                pd.isna(
                    current_lat
                )
                or pd.isna(
                    current_longitude
                )
            ):
                continue

            previous_locations = []

            for previous_position in range(
                position
            ):

                previous_time = (
                    group[
                        "transaction_time"
                    ].iloc[
                        previous_position
                    ]
                )

                if not (
                    previous_time
                    < current_time
                ):
                    continue

                previous_lat = (
                    latitudes.iloc[
                        previous_position
                    ]
                )

                previous_longitude = (
                    longitudes.iloc[
                        previous_position
                    ]
                )

                if (
                    pd.isna(
                        previous_lat
                    )
                    or pd.isna(
                        previous_longitude
                    )
                ):
                    continue

                previous_locations.append(
                    (
                        float(
                            previous_lat
                        ),
                        float(
                            previous_longitude
                        ),
                    )
                )

            if not previous_locations:
                continue

            distances = []

            for (
                previous_lat,
                previous_longitude,
            ) in previous_locations:

                distance = (
                    haversine_distance_km(
                        previous_lat,
                        previous_longitude,
                        float(
                            current_lat
                        ),
                        float(
                            current_longitude
                        ),
                    )
                )

                distances.append(
                    distance
                )

            if distances:

                data.loc[
                    index,
                    "distance_from_usual_location",
                ] = float(
                    min(
                        distances
                    )
                )

    print(
        "Calculating merchant features..."
    )

    for (
        user_id,
        cc_num,
    ), group in grouped:

        indices = group.index

        merchants = (
            group["merchant"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
            .tolist()
        )

        for position, index in enumerate(
            indices
        ):

            current_time = (
                group[
                    "transaction_time"
                ].iloc[
                    position
                ]
            )

            current_merchant = (
                merchants[
                    position
                ]
            )

            previous_merchants = set()

            for previous_position in range(
                position
            ):

                previous_time = (
                    group[
                        "transaction_time"
                    ].iloc[
                        previous_position
                    ]
                )

                if (
                    previous_time
                    < current_time
                ):

                    previous_merchants.add(
                        merchants[
                            previous_position
                        ]
                    )

            if previous_merchants:

                data.loc[
                    index,
                    "new_merchant_indicator",
                ] = float(
                    current_merchant
                    not in previous_merchants
                )

    print(
        "Calculating city features..."
    )

    for (
        user_id,
        cc_num,
    ), group in grouped:

        indices = group.index

        cities = (
            group["city"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
            .tolist()
        )

        for position, index in enumerate(
            indices
        ):

            current_time = (
                group[
                    "transaction_time"
                ].iloc[
                    position
                ]
            )

            current_city = (
                cities[
                    position
                ]
            )

            previous_cities = set()

            for previous_position in range(
                position
            ):

                previous_time = (
                    group[
                        "transaction_time"
                    ].iloc[
                        previous_position
                    ]
                )

                if (
                    previous_time
                    < current_time
                ):

                    previous_cities.add(
                        cities[
                            previous_position
                        ]
                    )

            if previous_cities:

                data.loc[
                    index,
                    "new_city_indicator",
                ] = float(
                    current_city
                    not in previous_cities
                )

    print(
        "Calculating device features..."
    )

    for (
        user_id,
        cc_num,
    ), group in grouped:

        indices = group.index

        devices = (
            group[
                "device_identifier"
            ]
            .fillna("")
            .astype(str)
            .str.strip()
            .tolist()
        )

        for position, index in enumerate(
            indices
        ):

            current_time = (
                group[
                    "transaction_time"
                ].iloc[
                    position
                ]
            )

            current_device = (
                devices[
                    position
                ]
            )

            if not current_device:
                continue

            previous_devices = set()

            for previous_position in range(
                position
            ):

                previous_time = (
                    group[
                        "transaction_time"
                    ].iloc[
                        previous_position
                    ]
                )

                if (
                    previous_time
                    < current_time
                    and devices[
                        previous_position
                    ]
                ):

                    previous_devices.add(
                        devices[
                            previous_position
                        ]
                    )

            if previous_devices:

                data.loc[
                    index,
                    "new_device_indicator",
                ] = float(
                    current_device
                    not in previous_devices
                )

    print(
        "Calculating transaction time features..."
    )

    for (
        user_id,
        cc_num,
    ), group in grouped:

        indices = group.index

        transaction_times = (
            group[
                "transaction_time"
            ].tolist()
        )

        for position, index in enumerate(
            indices
        ):

            current_time = (
                transaction_times[
                    position
                ]
            )

            previous_times = [
                previous_time
                for previous_position, previous_time
                in enumerate(transaction_times)
                if previous_position < position
                and previous_time < current_time
            ]

            if previous_times:

                previous_time = max(
                    previous_times
                )

                time_difference = (
                    current_time
                    - previous_time
                )

                data.loc[
                    index,
                    "time_since_previous_transaction",
                ] = float(
                    time_difference.total_seconds()
                )

    data[
        BEHAVIORAL_FEATURES
    ] = (
        data[
            BEHAVIORAL_FEATURES
        ]
        .replace(
            [
                float("inf"),
                -float("inf"),
            ],
            0.0,
        )
        .fillna(0.0)
    )

    return data


def create_model():

    model = (
        preprocessing.StandardScaler()
        |
        anomaly.HalfSpaceTrees(
            n_trees=25,
            height=8,
            window_size=100,
            seed=42,
        )
    )

    return model


def train():

    print("=" * 60)
    print(
        "RIVER USER + CARD ONLINE ANOMALY MODEL"
    )
    print("=" * 60)

    df = load_transactions()

    df = calculate_behavioral_features(
        df
    )

    print()
    print("=" * 60)
    print(
        "PREPARING USER + CARD RIVER FEATURES"
    )
    print("=" * 60)

    print()
    print(
        "Behavioral Feature Count :",
        len(
            BEHAVIORAL_FEATURES
        ),
    )

    for index, feature in enumerate(
        BEHAVIORAL_FEATURES,
        start=1,
    ):

        print(
            f"{index:02d}. {feature}"
        )

    print()
    print(
        "Behavioral Feature Preview:"
    )

    print(
        df[
            [
                "user_id",
                "cc_num",
                "transaction_time",
            ]
            + BEHAVIORAL_FEATURES
        ]
        .tail(20)
        .to_string(
            index=False
        )
    )

    model = create_model()

    print()
    print("=" * 60)
    print(
        "ONLINE / INCREMENTAL LEARNING"
    )
    print("=" * 60)

    trained_rows = 0

    for _, row in df.iterrows():

        features = {
            feature: float(
                row[feature]
            )
            for feature in BEHAVIORAL_FEATURES
        }

        model.learn_one(
            features
        )

        trained_rows += 1

    print()
    print(
        "Transactions Learned :",
        trained_rows,
    )

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(
        model,
        MODEL_PATH,
    )

    print()
    print("=" * 60)
    print("RIVER MODEL SAVED")
    print("=" * 60)

    print()
    print(
        f"Saved -> {MODEL_PATH}"
    )

    print()
    print("=" * 60)
    print("RIVER TRAINING SUMMARY")
    print("=" * 60)

    print()
    print(
        "SQL Transactions Loaded :",
        len(df),
    )

    print(
        "Unique Users            :",
        df["user_id"].nunique(),
    )

    print(
        "Unique Cards            :",
        df["cc_num"].nunique(),
    )

    print(
        "Unique User + Card      :",
        df[
            GROUP_COLUMNS
        ]
        .drop_duplicates()
        .shape[0],
    )

    print(
        "Transactions Learned    :",
        trained_rows,
    )

    print(
        "Behavioral Features     :",
        len(
            BEHAVIORAL_FEATURES
        ),
    )

    print(
        "Model                   :",
        "HalfSpaceTrees",
    )

    print(
        "Trees                   :",
        25,
    )

    print(
        "Tree Height             :",
        8,
    )

    print(
        "Window Size             :",
        100,
    )

    print(
        "Learning Type           :",
        "Online / Incremental",
    )

    print(
        "Behavioral Identity     :",
        "(user_id, cc_num)",
    )

    print(
        "History Isolation       :",
        "Each user + card combination",
    )

    print(
        "Model Architecture      :",
        "One global River model",
    )

    print(
        "Distance Metric         :",
        "Haversine / kilometers",
    )

    print(
        "Model Path              :",
        MODEL_PATH,
    )

    print()
    print(
        "Each behavioral feature is calculated "
        "only from previous transactions belonging "
        "to the same user_id + cc_num combination."
    )

    print()
    print(
        "Distance from usual location is calculated "
        "using Haversine distance in kilometers."
    )

    print()
    print("=" * 60)
    print(
        "RIVER USER + CARD TRAINING COMPLETED"
    )
    print("=" * 60)

    return model


if __name__ == "__main__":
    train()