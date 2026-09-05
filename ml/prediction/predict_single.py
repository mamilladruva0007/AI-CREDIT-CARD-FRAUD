from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sqlalchemy import text

from backend.app.database.connection import engine
from ml.prediction.risk_score import calculate_risk_score
from ml.prediction.shap_analysis import explain_prediction


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"

RF_MODEL_PATH = MODEL_DIR / "random_forest.pkl"
RIVER_MODEL_PATH = MODEL_DIR / "river_anomaly.pkl"

FINAL_FRAUD_RISK_THRESHOLD = 70.0
ANOMALY_THRESHOLD = 0.5
EARTH_RADIUS_KM = 6371.0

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


# ============================================================
# RANDOM FOREST
# ============================================================

def load_random_forest_artifact():

    if not RF_MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Random Forest model not found: {RF_MODEL_PATH}"
        )

    artifact = joblib.load(RF_MODEL_PATH)

    if not isinstance(artifact, dict):
        raise TypeError(
            "Random Forest artifact must be a dictionary."
        )

    required = [
        "model",
        "preprocessor",
        "features",
        "categorical_features",
        "numerical_features",
    ]

    missing = [
        key for key in required
        if key not in artifact
    ]

    if missing:
        raise KeyError(
            "Random Forest artifact missing: "
            + ", ".join(missing)
        )

    return artifact


def build_transaction(
    cc_num: str,
    merchant: str,
    category: str,
    amount: float,
    city: str,
    state: str,
    zip: float,
    lat: float,
    long: float,
    gender: str,
    job: str,
    city_pop: float,
    customer_age: float,
):

    transaction = pd.DataFrame([
        {
            "cc_num": str(cc_num),
            "merchant": str(merchant),
            "category": str(category),
            "city": str(city),
            "state": str(state),
            "gender": str(gender),
            "job": str(job),
            "amount": float(amount),
            "zip": float(zip),
            "lat": float(lat),
            "long": float(long),
            "city_pop": float(city_pop),
            "customer_age": float(customer_age),
        }
    ])

    artifact = load_random_forest_artifact()

    features = list(artifact["features"])

    missing = [
        feature
        for feature in features
        if feature not in transaction.columns
    ]

    if missing:
        raise ValueError(
            "Missing Random Forest features: "
            + ", ".join(missing)
        )

    return transaction[features]


def predict_random_forest(transaction):

    artifact = load_random_forest_artifact()

    model = artifact["model"]
    preprocessor = artifact["preprocessor"]

    processed = preprocessor.transform(transaction)

    expected = getattr(
        model,
        "n_features_in_",
        None,
    )

    actual = processed.shape[1]

    if (
        expected is not None
        and expected != actual
    ):
        raise ValueError(
            f"Random Forest feature mismatch: "
            f"generated {actual}, expected {expected}"
        )

    probabilities = model.predict_proba(processed)[0]

    if len(probabilities) < 2:
        raise ValueError(
            "Random Forest is not a binary classifier."
        )

    fraud_probability = float(probabilities[1])

    prediction = int(
        model.predict(processed)[0]
    )

    return (
        fraud_probability,
        bool(prediction == 1),
        processed,
        model,
        preprocessor,
    )


# ============================================================
# SQL HISTORY
# ============================================================

def load_user_card_history(
    user_id: int,
    cc_num: str,
):

    query = text("""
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
        ORDER BY transaction_time
    """)

    with engine.connect() as connection:

        history = pd.read_sql(
            query,
            connection,
            params={
                "user_id": int(user_id),
                "cc_num": str(cc_num),
            },
        )

    return history


# ============================================================
# HAVERSINE
# ============================================================

def haversine_distance_km(
    lat1,
    lon1,
    lat2,
    lon2,
):

    lat1 = np.radians(float(lat1))
    lon1 = np.radians(float(lon1))
    lat2 = np.radians(float(lat2))
    lon2 = np.radians(float(lon2))

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        +
        np.cos(lat1)
        * np.cos(lat2)
        * np.sin(dlon / 2) ** 2
    )

    a = np.clip(a, 0.0, 1.0)

    c = 2 * np.arcsin(np.sqrt(a))

    return float(EARTH_RADIUS_KM * c)


# ============================================================
# BEHAVIORAL FEATURES
# ============================================================

def calculate_behavioral_features(
    history,
    transaction_time,
    merchant,
    city,
    amount,
    lat,
    longitude,
    device_identifier,
):

    if history.empty:
        return {}

    history = history.copy()

    history["transaction_time"] = pd.to_datetime(
        history["transaction_time"],
        errors="coerce",
    )

    history["amount"] = pd.to_numeric(
        history["amount"],
        errors="coerce",
    )

    history = history.dropna(
        subset=["transaction_time"]
    )

    current_time = pd.to_datetime(
        transaction_time,
        errors="coerce",
    )

    if pd.isna(current_time):
        raise ValueError(
            "Invalid transaction_time."
        )

    previous = history[
        history["transaction_time"] < current_time
    ].copy()

    if previous.empty:
        return {}

    # --------------------------------------------------------
    # FREQUENCY
    # --------------------------------------------------------

    one_hour_start = (
        current_time - pd.Timedelta(hours=1)
    )

    day_start = (
        current_time - pd.Timedelta(hours=24)
    )

    frequency_1h = int(
        (
            previous["transaction_time"]
            >= one_hour_start
        ).sum()
    )

    frequency_24h = int(
        (
            previous["transaction_time"]
            >= day_start
        ).sum()
    )

    # --------------------------------------------------------
    # AMOUNT
    # --------------------------------------------------------

    amounts = previous["amount"].dropna()

    if amounts.empty:
        average_amount = float(amount)
    else:
        average_amount = float(amounts.mean())

    amount_deviation = abs(
        float(amount) - average_amount
    )

    # --------------------------------------------------------
    # LOCATION
    # --------------------------------------------------------

    distance = 0.0

    if (
        lat is not None
        and longitude is not None
        and "lat" in previous.columns
        and "longitude" in previous.columns
    ):

        previous_lat = pd.to_numeric(
            previous["lat"],
            errors="coerce",
        )

        previous_lon = pd.to_numeric(
            previous["longitude"],
            errors="coerce",
        )

        valid = (
            previous_lat.notna()
            & previous_lon.notna()
        )

        distances = []

        for p_lat, p_lon in zip(
            previous_lat[valid],
            previous_lon[valid],
        ):

            distances.append(
                haversine_distance_km(
                    p_lat,
                    p_lon,
                    lat,
                    longitude,
                )
            )

        if distances:
            distance = float(min(distances))

    # --------------------------------------------------------
    # MERCHANT
    # --------------------------------------------------------

    previous_merchants = set(
        previous["merchant"]
        .dropna()
        .astype(str)
        .str.strip()
        .str.lower()
    )

    current_merchant = (
        str(merchant)
        .strip()
        .lower()
    )

    new_merchant = float(
        current_merchant
        not in previous_merchants
    )

    # --------------------------------------------------------
    # CITY
    # --------------------------------------------------------

    previous_cities = set(
        previous["city"]
        .dropna()
        .astype(str)
        .str.strip()
        .str.lower()
    )

    current_city = (
        str(city)
        .strip()
        .lower()
    )

    new_city = float(
        current_city
        not in previous_cities
    )

    # --------------------------------------------------------
    # DEVICE
    # --------------------------------------------------------

    previous_devices = set()

    if "device_identifier" in previous.columns:

        previous_devices = set(
            previous["device_identifier"]
            .dropna()
            .astype(str)
            .str.strip()
        )

    if device_identifier:

        new_device = float(
            str(device_identifier).strip()
            not in previous_devices
        )

    else:

        new_device = 0.0

    # --------------------------------------------------------
    # TIME SINCE PREVIOUS
    # --------------------------------------------------------

    previous_time = previous[
        "transaction_time"
    ].max()

    time_since_previous = (
        current_time - previous_time
    ).total_seconds()

    return {
        "transaction_frequency_1h":
            float(frequency_1h),

        "transaction_frequency_24h":
            float(frequency_24h),

        "average_transaction_amount":
            float(average_amount),

        "amount_deviation":
            float(amount_deviation),

        "distance_from_usual_location":
            float(distance),

        "new_merchant_indicator":
            float(new_merchant),

        "new_city_indicator":
            float(new_city),

        "new_device_indicator":
            float(new_device),

        "time_since_previous_transaction":
            float(max(0, time_since_previous)),
    }


# ============================================================
# RIVER
# ============================================================

def load_river_model():

    if not RIVER_MODEL_PATH.exists():
        raise FileNotFoundError(
            f"River model not found: {RIVER_MODEL_PATH}"
        )

    model = joblib.load(
        RIVER_MODEL_PATH
    )

    if not hasattr(model, "score_one"):
        raise TypeError(
            "River model does not provide score_one()."
        )

    if not hasattr(model, "learn_one"):
        raise TypeError(
            "River model does not provide learn_one()."
        )

    return model


def save_river_model(model):

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(
        model,
        RIVER_MODEL_PATH,
    )


def river_score_and_learn(
    model,
    behavioral_features,
):

    features = {
        feature: float(
            behavioral_features.get(
                feature,
                0.0,
            )
        )
        for feature in BEHAVIORAL_FEATURES
    }

    # ========================================================
    # 1. SCORE
    # ========================================================

    raw_score = float(
        model.score_one(features)
    )

    if not np.isfinite(raw_score):
        raw_score = 0.0

    anomaly_score = max(
        0.0,
        min(
            1.0,
            raw_score,
        ),
    )

    # ========================================================
    # 2. DECISION
    # ========================================================

    is_anomaly = (
        anomaly_score
        >= ANOMALY_THRESHOLD
    )

    # ========================================================
    # 3. LEARN
    # ========================================================

    model.learn_one(
        features
    )

    # ========================================================
    # 4. SAVE
    # ========================================================

    save_river_model(
        model
    )

    return (
        anomaly_score,
        bool(is_anomaly),
        features,
    )


# ============================================================
# INSERT TRANSACTION
# ============================================================

def save_transaction_to_sql(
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
    is_fraud,
):

    query = text("""
        INSERT INTO transactions (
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
        )
        VALUES (
            :user_id,
            :cc_num,
            :transaction_time,
            :merchant,
            :category,
            :amount,
            :city,
            :state,
            :lat,
            :longitude,
            :device_identifier,
            :device_type,
            :transaction_source,
            :is_fraud
        )
    """)

    with engine.begin() as connection:

        connection.execute(
            query,
            {
                "user_id": int(user_id),
                "cc_num": str(cc_num),
                "transaction_time": transaction_time,
                "merchant": merchant,
                "category": category,
                "amount": float(amount),
                "city": city,
                "state": state,
                "lat": lat,
                "longitude": longitude,
                "device_identifier": device_identifier,
                "device_type": device_type,
                "transaction_source": transaction_source,
                "is_fraud": bool(is_fraud),
            },
        )


# ============================================================
# COMPLETE PREDICTION
# ============================================================

def predict_transaction(
    user_id: int,
    cc_num: str,
    transaction_time,
    merchant: str,
    category: str,
    amount: float,
    city: str,
    state: str,
    zip: float,
    lat: float,
    long: float,
    gender: str,
    job: str,
    city_pop: float,
    customer_age: float,
    device_identifier=None,
    device_type=None,
    transaction_source=None,
):

    print()
    print("=" * 60)
    print("PROCESSING TRANSACTION")
    print("=" * 60)

    # ========================================================
    # STEP 1 — RANDOM FOREST
    # ========================================================

    transaction = build_transaction(
        cc_num,
        merchant,
        category,
        amount,
        city,
        state,
        zip,
        lat,
        long,
        gender,
        job,
        city_pop,
        customer_age,
    )

    (
        fraud_probability,
        rf_prediction,
        processed_features,
        rf_model,
        preprocessor,
    ) = predict_random_forest(
        transaction
    )

    print()
    print("Random Forest Fraud Probability:",
          round(fraud_probability, 4))

    # ========================================================
    # STEP 2 — LOAD PREVIOUS SQL HISTORY
    # ========================================================

    history = load_user_card_history(
        user_id,
        cc_num,
    )

    current_time = pd.to_datetime(
        transaction_time
    )

    previous_history = history[
        pd.to_datetime(
            history["transaction_time"],
            errors="coerce",
        ) < current_time
    ]

    history_count = len(
        previous_history
    )

    print(
        "Previous User + Card Transactions:",
        history_count,
    )

    # ========================================================
    # STEP 3 — BEHAVIORAL FEATURES
    # ========================================================

    behavioral = (
        calculate_behavioral_features(
            history=history,
            transaction_time=transaction_time,
            merchant=merchant,
            city=city,
            amount=amount,
            lat=lat,
            longitude=long,
            device_identifier=device_identifier,
        )
    )

    # ========================================================
    # STEP 4 — RIVER
    # ========================================================

    river_updated = False

    if behavioral:

        river_model = load_river_model()

        (
            anomaly_score,
            is_anomaly,
            river_features,
        ) = river_score_and_learn(
            river_model,
            behavioral,
        )

        river_updated = True

    else:

        anomaly_score = 0.0
        is_anomaly = False
        river_features = None

    print(
        "River Anomaly Score:",
        round(anomaly_score, 4),
    )

    print(
        "River Model Updated:",
        river_updated,
    )

    # ========================================================
    # STEP 5 — RISK SCORE
    # ========================================================

    risk_score = calculate_risk_score(
        fraud_probability=fraud_probability,
        anomaly_score=anomaly_score,
        amount=float(amount),
    )

    final_is_fraud = bool(
        rf_prediction
        or risk_score >= FINAL_FRAUD_RISK_THRESHOLD
    )

    # ========================================================
    # STEP 6 — SHAP
    # ========================================================

    explanation = explain_prediction(
        transaction=transaction,
        processed_features=processed_features,
        model=rf_model,
        preprocessor=preprocessor,
    )

    # ========================================================
    # STEP 7 — SAVE CURRENT TRANSACTION TO SQL
    # ========================================================

    save_transaction_to_sql(
        user_id=user_id,
        cc_num=cc_num,
        transaction_time=transaction_time,
        merchant=merchant,
        category=category,
        amount=amount,
        city=city,
        state=state,
        lat=lat,
        longitude=long,
        device_identifier=device_identifier,
        device_type=device_type,
        transaction_source=transaction_source,
        is_fraud=final_is_fraud,
    )

    print()
    print(
        "Transaction saved to SQL:",
        True,
    )

    # ========================================================
    # RESULT
    # ========================================================

    result = {
        "user_id": int(user_id),
        "cc_num": str(cc_num),

        "fraud_probability":
            round(fraud_probability, 4),

        "random_forest_prediction":
            bool(rf_prediction),

        "anomaly_score":
            round(anomaly_score, 4),

        "is_anomaly":
            bool(is_anomaly),

        "history_available":
            bool(not history.empty),

        "history_count":
            int(history_count),

        "behavioral_features":
            river_features,

        "river_model_updated":
            river_updated,

        "risk_score":
            float(risk_score),

        "final_fraud_threshold":
            FINAL_FRAUD_RISK_THRESHOLD,

        "is_fraud":
            bool(final_is_fraud),

        "transaction_saved":
            True,

        "explanation":
            explanation,
    }

    return result


# ============================================================
# PRINT RESULT
# ============================================================

def print_result(result):

    print()
    print("=" * 60)
    print("SINGLE TRANSACTION PREDICTION")
    print("=" * 60)

    print()
    print(
        "User ID                 :",
        result["user_id"],
    )

    print(
        "Card Number             :",
        result["cc_num"],
    )

    print()

    print(
        "Random Forest Fraud     :",
        result["random_forest_prediction"],
    )

    print(
        "Fraud Probability       :",
        result["fraud_probability"],
    )

    print()

    print(
        "River Anomaly           :",
        result["is_anomaly"],
    )

    print(
        "Anomaly Score           :",
        result["anomaly_score"],
    )

    print(
        "River Model Updated     :",
        result["river_model_updated"],
    )

    print()

    print(
        "Previous History Count  :",
        result["history_count"],
    )

    print(
        "Transaction Saved       :",
        result["transaction_saved"],
    )

    print()

    print(
        "Risk Score              :",
        result["risk_score"],
    )

    print(
        "Fraud Risk Threshold    :",
        result["final_fraud_threshold"],
    )

    print()

    print(
        "FINAL FRAUD DECISION    :",
        result["is_fraud"],
    )

    print()

    print("Behavioral Features")
    print("-" * 60)

    if result["behavioral_features"]:

        for key, value in result[
            "behavioral_features"
        ].items():

            print(
                f"{key:40} : {value}"
            )

    else:

        print(
            "No previous behavioral history."
        )

    print()

    print("Explanation:")
    print(result["explanation"])

    print()
    print("=" * 60)


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    transactions = [

        {
            "user_id": 1,
            "cc_num": "1234567890123456",
            "transaction_time": "2026-08-21 20:00:00",
            "merchant": "Amazon",
            "category": "electronics",
            "amount": 5000.0,
            "city": "Hyderabad",
            "state": "Telangana",
            "zip": 500001,
            "lat": 17.3850,
            "long": 78.4867,
            "gender": "Male",
            "job": "Software Engineer",
            "city_pop": 6809970,
            "customer_age": 22,
            "device_identifier": "DEVICE-001",
            "device_type": "mobile",
            "transaction_source": "web",
        },

        {
            "user_id": 1,
            "cc_num": "1234567890123456",
            "transaction_time": "2026-08-21 21:00:00",
            "merchant": "Flipkart",
            "category": "electronics",
            "amount": 2500.0,
            "city": "Hyderabad",
            "state": "Telangana",
            "zip": 500001,
            "lat": 17.3850,
            "long": 78.4867,
            "gender": "Male",
            "job": "Software Engineer",
            "city_pop": 6809970,
            "customer_age": 22,
            "device_identifier": "DEVICE-001",
            "device_type": "mobile",
            "transaction_source": "web",
        },
    ]

    for index, transaction in enumerate(
        transactions,
        start=1,
    ):

        print()
        print("=" * 70)
        print(
            f"TEST TRANSACTION {index}"
        )
        print("=" * 70)

        print()
        print(
            "User ID:",
            transaction["user_id"],
        )

        print(
            "Card:",
            transaction["cc_num"],
        )

        print(
            "Time:",
            transaction["transaction_time"],
        )

        print(
            "Merchant:",
            transaction["merchant"],
        )

        print(
            "Amount:",
            transaction["amount"],
        )

        print()

        result = predict_transaction(
            **transaction
        )

        print()
        print(
            "-" * 70
        )

        print(
            "RANDOM FOREST"
        )

        print(
            "Fraud Probability:",
            result[
                "fraud_probability"
            ],
        )

        print(
            "Random Forest Fraud:",
            result[
                "random_forest_prediction"
            ],
        )

        print()
        print(
            "RIVER"
        )

        print(
            "Previous History Count:",
            result[
                "history_count"
            ],
        )

        print(
            "Anomaly Score:",
            result[
                "anomaly_score"
            ],
        )

        print(
            "River Anomaly:",
            result[
                "is_anomaly"
            ],
        )

        print(
            "River Model Updated:",
            result.get(
                "river_model_updated",
                True,
            ),
        )

        print()
        print(
            "RISK"
        )

        print(
            "Risk Score:",
            result[
                "risk_score"
            ],
        )

        print(
            "Final Fraud Decision:",
            result[
                "is_fraud"
            ],
        )

        print(
            "-" * 70
        )

        print()

    print("=" * 70)
    print(
        "TWO TRANSACTION ONLINE LEARNING TEST COMPLETED"
    )
    print("=" * 70)