from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sqlalchemy import text

from backend.app.database.connection import engine


# ==========================================================
# PATHS
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_DIR = PROJECT_ROOT / "ml" / "models"

MODEL_PATH = MODEL_DIR / "river_anomaly.pkl"


# ==========================================================
# CONFIGURATION
# ==========================================================

ANOMALY_THRESHOLD = 0.5

EARTH_RADIUS_KM = 6371.0


# ==========================================================
# RIVER FEATURES
# ==========================================================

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


# ==========================================================
# LOAD RIVER MODEL
# ==========================================================

def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"River anomaly model not found: {MODEL_PATH}"
        )

    if MODEL_PATH.stat().st_size == 0:

        raise ValueError(
            f"River anomaly model is empty: {MODEL_PATH}"
        )

    model = joblib.load(
        MODEL_PATH
    )

    if not hasattr(
        model,
        "score_one",
    ):

        raise TypeError(
            "Loaded River model does not provide score_one()."
        )

    if not hasattr(
        model,
        "learn_one",
    ):

        raise TypeError(
            "Loaded River model does not provide learn_one()."
        )

    return model


# ==========================================================
# SAVE RIVER MODEL
# ==========================================================

def save_model(
    model,
):

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = (
        MODEL_PATH.with_suffix(
            ".tmp"
        )
    )

    joblib.dump(
        model,
        temporary_path,
    )

    temporary_path.replace(
        MODEL_PATH
    )


# ==========================================================
# LOAD TRANSACTION HISTORY
# ==========================================================

def load_transaction_history(
    user_id: int,
    cc_num: str,
) -> pd.DataFrame:

    query = text(
        """
        SELECT
            transaction_id,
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
        WHERE user_id = :user_id
          AND cc_num = :cc_num
          AND transaction_time IS NOT NULL
        ORDER BY transaction_time ASC
        """
    )

    with engine.connect() as connection:

        history = pd.read_sql(
            query,
            connection,
            params={
                "user_id": int(user_id),
                "cc_num": str(cc_num),
            },
        )

    if history.empty:

        return history

    history["transaction_time"] = pd.to_datetime(
        history["transaction_time"],
        errors="coerce",
    )

    history = history.dropna(
        subset=[
            "transaction_time"
        ]
    )

    return (
        history
        .sort_values(
            "transaction_time"
        )
        .reset_index(
            drop=True
        )
    )


# ==========================================================
# HAVERSINE DISTANCE
# ==========================================================

def haversine_distance_km(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:

    lat1 = np.radians(
        float(lat1)
    )

    lon1 = np.radians(
        float(lon1)
    )

    lat2 = np.radians(
        float(lat2)
    )

    lon2 = np.radians(
        float(lon2)
    )

    delta_lat = (
        lat2 - lat1
    )

    delta_lon = (
        lon2 - lon1
    )

    a = (
        np.sin(
            delta_lat / 2.0
        ) ** 2
        +
        np.cos(lat1)
        *
        np.cos(lat2)
        *
        np.sin(
            delta_lon / 2.0
        ) ** 2
    )

    a = np.clip(
        a,
        0.0,
        1.0,
    )

    c = (
        2.0
        *
        np.arcsin(
            np.sqrt(a)
        )
    )

    return float(
        EARTH_RADIUS_KM * c
    )


# ==========================================================
# CALCULATE DISTANCE
# ==========================================================

def calculate_distance(
    previous_history: pd.DataFrame,
    lat: float | None,
    longitude: float | None,
) -> float:

    if (
        lat is None
        or longitude is None
        or previous_history.empty
    ):

        return 0.0

    try:

        current_lat = float(
            lat
        )

        current_lon = float(
            longitude
        )

    except (
        TypeError,
        ValueError,
    ):

        return 0.0

    if not (
        np.isfinite(
            current_lat
        )
        and
        np.isfinite(
            current_lon
        )
    ):

        return 0.0

    if (
        "lat" not in previous_history.columns
        or
        "longitude" not in previous_history.columns
    ):

        return 0.0

    previous_lat = pd.to_numeric(
        previous_history["lat"],
        errors="coerce",
    )

    previous_lon = pd.to_numeric(
        previous_history["longitude"],
        errors="coerce",
    )

    valid = (
        previous_lat.notna()
        &
        previous_lon.notna()
    )

    previous_lat = (
        previous_lat[valid]
    )

    previous_lon = (
        previous_lon[valid]
    )

    if previous_lat.empty:

        return 0.0

    distances = []

    for (
        previous_latitude,
        previous_longitude,
    ) in zip(
        previous_lat,
        previous_lon,
    ):

        try:

            distance = (
                haversine_distance_km(
                    lat1=float(
                        previous_latitude
                    ),
                    lon1=float(
                        previous_longitude
                    ),
                    lat2=current_lat,
                    lon2=current_lon,
                )
            )

            distances.append(
                distance
            )

        except (
            TypeError,
            ValueError,
        ):

            continue

    if not distances:

        return 0.0

    return float(
        min(
            distances
        )
    )


# ==========================================================
# CALCULATE BEHAVIORAL FEATURES
# ==========================================================

def calculate_behavioral_features(
    history: pd.DataFrame,
    transaction_time,
    merchant: str,
    city: str,
    amount: float,
    lat: float | None,
    longitude: float | None,
    device_identifier: str | None,
) -> dict[str, float]:

    if history.empty:

        return {}

    data = history.copy()

    data["transaction_time"] = pd.to_datetime(
        data["transaction_time"],
        errors="coerce",
    )

    data["amount"] = pd.to_numeric(
        data["amount"],
        errors="coerce",
    )

    data = data.dropna(
        subset=[
            "transaction_time"
        ]
    )

    current_time = pd.to_datetime(
        transaction_time,
        errors="coerce",
    )

    if pd.isna(
        current_time
    ):

        raise ValueError(
            "Invalid transaction_time."
        )

    previous_history = data[
        data["transaction_time"]
        <
        current_time
    ].copy()

    if previous_history.empty:

        return {}

    previous_history = (
        previous_history
        .sort_values(
            "transaction_time"
        )
    )

    # ------------------------------------------------------
    # Transaction frequency - 1 hour
    # ------------------------------------------------------

    one_hour_start = (
        current_time
        -
        pd.Timedelta(
            hours=1
        )
    )

    transaction_frequency_1h = float(
        (
            previous_history[
                "transaction_time"
            ]
            >= one_hour_start
        ).sum()
    )

    # ------------------------------------------------------
    # Transaction frequency - 24 hours
    # ------------------------------------------------------

    twenty_four_hour_start = (
        current_time
        -
        pd.Timedelta(
            hours=24
        )
    )

    transaction_frequency_24h = float(
        (
            previous_history[
                "transaction_time"
            ]
            >= twenty_four_hour_start
        ).sum()
    )

    # ------------------------------------------------------
    # Average transaction amount
    # ------------------------------------------------------

    previous_amounts = (
        previous_history[
            "amount"
        ]
        .dropna()
    )

    if previous_amounts.empty:

        average_transaction_amount = float(
            amount
        )

    else:

        average_transaction_amount = float(
            previous_amounts.mean()
        )

    # ------------------------------------------------------
    # Amount deviation
    # ------------------------------------------------------

    amount_deviation = abs(
        float(amount)
        -
        average_transaction_amount
    )

    # ------------------------------------------------------
    # Location distance
    # ------------------------------------------------------

    distance_from_usual_location = (
        calculate_distance(
            previous_history=previous_history,
            lat=lat,
            longitude=longitude,
        )
    )

    # ------------------------------------------------------
    # Merchant novelty
    # ------------------------------------------------------

    previous_merchants = set(
        previous_history[
            "merchant"
        ]
        .dropna()
        .astype(str)
        .str.strip()
        .str.lower()
    )

    current_merchant = (
        str(
            merchant
        )
        .strip()
        .lower()
    )

    new_merchant_indicator = float(
        current_merchant
        not in previous_merchants
    )

    # ------------------------------------------------------
    # City novelty
    # ------------------------------------------------------

    previous_cities = set(
        previous_history[
            "city"
        ]
        .dropna()
        .astype(str)
        .str.strip()
        .str.lower()
    )

    current_city = (
        str(
            city
        )
        .strip()
        .lower()
    )

    new_city_indicator = float(
        current_city
        not in previous_cities
    )

    # ------------------------------------------------------
    # Device novelty
    # ------------------------------------------------------

    previous_devices = set()

    if (
        "device_identifier"
        in previous_history.columns
    ):

        previous_devices = set(
            previous_history[
                "device_identifier"
            ]
            .dropna()
            .astype(str)
            .str.strip()
        )

    if device_identifier:

        current_device = (
            str(
                device_identifier
            )
            .strip()
        )

        new_device_indicator = float(
            current_device
            not in previous_devices
        )

    else:

        new_device_indicator = 0.0

    # ------------------------------------------------------
    # Time since previous transaction
    # ------------------------------------------------------

    previous_transaction_time = (
        previous_history[
            "transaction_time"
        ].max()
    )

    time_since_previous_transaction = max(
        0.0,
        float(
            (
                current_time
                -
                previous_transaction_time
            ).total_seconds()
        ),
    )

    # ------------------------------------------------------
    # Final behavioral feature dictionary
    # ------------------------------------------------------

    return {

        "transaction_frequency_1h":
            transaction_frequency_1h,

        "transaction_frequency_24h":
            transaction_frequency_24h,

        "average_transaction_amount":
            average_transaction_amount,

        "amount_deviation":
            amount_deviation,

        "distance_from_usual_location":
            distance_from_usual_location,

        "new_merchant_indicator":
            new_merchant_indicator,

        "new_city_indicator":
            new_city_indicator,

        "new_device_indicator":
            new_device_indicator,

        "time_since_previous_transaction":
            time_since_previous_transaction,
    }


# ==========================================================
# PREPARE RIVER FEATURES
# ==========================================================

def prepare_river_features(
    behavioral_features: dict[str, float],
) -> dict[str, float]:

    return {

        feature: float(
            behavioral_features.get(
                feature,
                0.0,
            )
        )

        for feature
        in BEHAVIORAL_FEATURES
    }


# ==========================================================
# CONVERT RIVER SCORE
# ==========================================================

def convert_river_score(
    raw_score: float,
) -> float:

    try:

        score = float(
            raw_score
        )

    except (
        TypeError,
        ValueError,
    ):

        return 0.0

    if not np.isfinite(
        score
    ):

        return 0.0

    return max(
        0.0,
        min(
            1.0,
            score
        ),
    )


# ==========================================================
# MODEL NAME
# ==========================================================

def get_model_name(
    model: Any,
) -> str:

    return type(
        model
    ).__name__


# ==========================================================
# EMPTY RESULT
# ==========================================================

def build_empty_result(
    user_id: int,
    cc_num: str,
    history_available: bool,
    history_count: int,
    message: str,
) -> dict:

    return {

        "user_id":
            int(user_id),

        "cc_num":
            str(cc_num),

        "history_available":
            bool(history_available),

        "has_transaction_history":
            bool(history_count > 0),

        "history_count":
            int(history_count),

        "is_anomaly":
            False,

        "anomaly_score":
            None,

        "raw_score":
            None,

        "decision_score":
            None,

        "behavioral_features":
            None,

        "model_type":
            None,

        "river_model_updated":
            False,

        "model_updated":
            False,

        "river_model_path":
            str(MODEL_PATH),

        "message":
            message,
    }


# ==========================================================
# DETECT ANOMALY
# ==========================================================

def detect_anomaly(
    user_id: int,
    cc_num: str,
    transaction_time,
    merchant: str,
    city: str,
    amount: float,
    lat: float | None,
    longitude: float | None,
    device_identifier: str | None = None,
    update_model: bool = True,
) -> dict:

    # ------------------------------------------------------
    # Load transaction history
    # ------------------------------------------------------

    history = load_transaction_history(
        user_id=user_id,
        cc_num=cc_num,
    )

    # ------------------------------------------------------
    # Validate transaction time
    # ------------------------------------------------------

    current_time = pd.to_datetime(
        transaction_time,
        errors="coerce",
    )

    if pd.isna(
        current_time
    ):

        raise ValueError(
            "Invalid transaction_time."
        )

    # ------------------------------------------------------
    # No history
    # ------------------------------------------------------

    if history.empty:

        return build_empty_result(
            user_id=user_id,
            cc_num=cc_num,
            history_available=False,
            history_count=0,
            message=(
                "No transaction history exists "
                "for this user and card. "
                "River anomaly detection skipped."
            ),
        )

    # ------------------------------------------------------
    # Normalize history time
    # ------------------------------------------------------

    history[
        "transaction_time"
    ] = pd.to_datetime(
        history[
            "transaction_time"
        ],
        errors="coerce",
    )

    history = history.dropna(
        subset=[
            "transaction_time"
        ]
    )

    # ------------------------------------------------------
    # Previous transactions only
    # ------------------------------------------------------

    previous_history = history[
        history[
            "transaction_time"
        ]
        <
        current_time
    ].copy()

    # ------------------------------------------------------
    # No previous transaction
    # ------------------------------------------------------

    if previous_history.empty:

        return build_empty_result(
            user_id=user_id,
            cc_num=cc_num,
            history_available=True,
            history_count=0,
            message=(
                "Transaction history exists, "
                "but no previous transaction exists "
                "before the supplied transaction time. "
                "River anomaly detection skipped."
            ),
        )

    # ------------------------------------------------------
    # Behavioral features
    # ------------------------------------------------------

    behavioral_features = (
        calculate_behavioral_features(

            history=history,

            transaction_time=current_time,

            merchant=merchant,

            city=city,

            amount=amount,

            lat=lat,

            longitude=longitude,

            device_identifier=device_identifier,

        )
    )

    if not behavioral_features:

        return build_empty_result(
            user_id=user_id,
            cc_num=cc_num,
            history_available=True,
            history_count=len(
                previous_history
            ),
            message=(
                "Behavioral features could not "
                "be calculated."
            ),
        )

    # ------------------------------------------------------
    # Prepare River input
    # ------------------------------------------------------

    river_features = (
        prepare_river_features(
            behavioral_features
        )
    )

    # ------------------------------------------------------
    # Load model
    # ------------------------------------------------------

    model = load_model()

    # ------------------------------------------------------
    # Debug information
    # ------------------------------------------------------

    print()
    print(
        "=" * 70
    )

    print(
        "RIVER ANOMALY DETECTION"
    )

    print(
        "=" * 70
    )

    print(
        "User ID:",
        user_id,
    )

    print(
        "Card:",
        cc_num,
    )

    print(
        "Previous transactions:",
        len(
            previous_history
        ),
    )

    print(
        "Model:",
        get_model_name(
            model
        ),
    )

    print()
    print(
        "Behavioral features:"
    )

    for (
        feature,
        value,
    ) in river_features.items():

        print(
            f"  {feature}: {value}"
        )

    # ------------------------------------------------------
    # River score
    # ------------------------------------------------------

    print()
    print(
        "Running score_one()..."
    )

    raw_score = float(
        model.score_one(
            river_features
        )
    )

    anomaly_score = (
        convert_river_score(
            raw_score
        )
    )

    decision_score = (
        anomaly_score
    )

    is_anomaly = (
        decision_score
        >= ANOMALY_THRESHOLD
    )

    print(
        "Raw score:",
        raw_score,
    )

    print(
        "Normalized anomaly score:",
        anomaly_score,
    )

    print(
        "Threshold:",
        ANOMALY_THRESHOLD,
    )

    print(
        "Is anomaly:",
        is_anomaly,
    )

    # ------------------------------------------------------
    # Online learning
    # ------------------------------------------------------

    river_model_updated = False

    if update_model:

        print()
        print(
            "Running learn_one()..."
        )

        model.learn_one(
            river_features
        )

        print(
            "learn_one() completed."
        )

        # --------------------------------------------------
        # Save updated model
        # --------------------------------------------------

        print(
            "Saving updated River model..."
        )

        save_model(
            model
        )

        print(
            "River model saved:"
        )

        print(
            MODEL_PATH
        )

        river_model_updated = True

    # ------------------------------------------------------
    # Final result
    # ------------------------------------------------------

    result = {

        "user_id":
            int(user_id),

        "cc_num":
            str(cc_num),

        "history_available":
            True,

        "has_transaction_history":
            True,

        "history_count":
            int(
                len(
                    previous_history
                )
            ),

        "is_anomaly":
            bool(
                is_anomaly
            ),

        "anomaly_score":
            round(
                anomaly_score,
                6,
            ),

        "raw_score":
            round(
                raw_score,
                6,
            ),

        "decision_score":
            round(
                decision_score,
                6,
            ),

        "behavioral_features": {

            key: float(
                value
            )

            for (
                key,
                value
            )
            in behavioral_features.items()

        },

        "model_type":
            get_model_name(
                model
            ),

        "river_model_updated":
            bool(
                river_model_updated
            ),

        "model_updated":
            bool(
                river_model_updated
            ),

        "river_model_path":
            str(
                MODEL_PATH
            ),

        "message":
            (
                "River score_one() → "
                "anomaly decision → "
                "learn_one() → "
                "model save completed."
            )
            if river_model_updated
            else
            (
                "River score_one() and "
                "anomaly decision completed. "
                "Model update was disabled."
            ),
    }

    print()
    print(
        "River Model Updated:",
        result[
            "river_model_updated"
        ],
    )

    print(
        "=" * 70
    )

    return result


# ==========================================================
# PRINT RESULT
# ==========================================================

def print_prediction_result(
    result: dict,
):

    print()

    print(
        "=" * 70
    )

    print(
        "RIVER ANOMALY PREDICTION RESULT"
    )

    print(
        "=" * 70
    )

    print()

    print(
        "User ID:",
        result.get(
            "user_id"
        ),
    )

    print(
        "Card Number:",
        result.get(
            "cc_num"
        ),
    )

    print(
        "Previous History Count:",
        result.get(
            "history_count"
        ),
    )

    print(
        "History Available:",
        result.get(
            "history_available"
        ),
    )

    print(
        "River Model Type:",
        result.get(
            "model_type"
        ),
    )

    print(
        "Anomaly Score:",
        result.get(
            "anomaly_score"
        ),
    )

    print(
        "Is Anomaly:",
        result.get(
            "is_anomaly"
        ),
    )

    print(
        "River Model Updated:",
        result.get(
            "river_model_updated"
        ),
    )

    print(
        "River Model Path:",
        result.get(
            "river_model_path"
        ),
    )

    print()

    print(
        "Behavioral Features"
    )

    print(
        "-" * 70
    )

    features = result.get(
        "behavioral_features"
    )

    if features:

        for (
            key,
            value
        ) in features.items():

            if (
                key ==
                "distance_from_usual_location"
            ):

                print(
                    f"{key:40} : "
                    f"{value:.6f} km"
                )

            else:

                print(
                    f"{key:40} : "
                    f"{value:.6f}"
                )

    else:

        print(
            "No behavioral features available."
        )

    print()

    print(
        result.get(
            "message"
        )
    )

    print()

    print(
        "=" * 70
    )


# ==========================================================
# DIRECT TEST
# ==========================================================

if __name__ == "__main__":

    result = detect_anomaly(

        user_id=1,

        cc_num=(
            "1234567890123456"
        ),

        transaction_time=(
            "2026-08-21 21:00:00"
        ),

        merchant="Flipkart",

        city="Hyderabad",

        amount=2500.0,

        lat=17.3850,

        longitude=78.4867,

        device_identifier=(
            "DEVICE-001"
        ),

        update_model=True,
    )

    print_prediction_result(
        result
    )