from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

RANDOM_FOREST_MODEL_PATH = (
    MODEL_DIR / "random_forest_fraud.pkl"
)

RIVER_MODEL_PATH = (
    MODEL_DIR / "river_anomaly.pkl"
)


RANDOM_FOREST_WEIGHT = 0.40
RIVER_WEIGHT = 0.60

LEGITIMATE_THRESHOLD = 0.40
FRAUD_THRESHOLD = 0.70


RANDOM_FOREST_FEATURES = [
    "cc_num",
    "merchant",
    "category",
    "city",
    "state",
    "gender",
    "job",
    "amount",
    "zip",
    "lat",
    "long",
    "city_pop",
    "customer_age",
]


RIVER_FEATURES = [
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


def load_random_forest_model():

    if not RANDOM_FOREST_MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Random Forest model not found: "
            f"{RANDOM_FOREST_MODEL_PATH}"
        )

    if RANDOM_FOREST_MODEL_PATH.stat().st_size == 0:
        raise ValueError(
            "Random Forest model file is empty."
        )

    return joblib.load(
        RANDOM_FOREST_MODEL_PATH
    )


def load_river_model():

    if not RIVER_MODEL_PATH.exists():
        raise FileNotFoundError(
            f"River model not found: "
            f"{RIVER_MODEL_PATH}"
        )

    if RIVER_MODEL_PATH.stat().st_size == 0:
        raise ValueError(
            "River model file is empty."
        )

    return joblib.load(
        RIVER_MODEL_PATH
    )


def calculate_river_score(
    model,
    river_features: dict,
) -> float:

    features = {
        feature: float(
            river_features[feature]
        )
        for feature in RIVER_FEATURES
    }

    raw_score = float(
        model.score_one(features)
    )

    if raw_score < 0.0:
        raw_score = 0.0

    if raw_score > 1.0:
        raw_score = 1.0

    return raw_score


def calculate_random_forest_score(
    model,
    transaction: dict,
) -> float:

    missing_features = [
        feature
        for feature in RANDOM_FOREST_FEATURES
        if feature not in transaction
    ]

    if missing_features:
        raise ValueError(
            "Missing Random Forest features: "
            + ", ".join(missing_features)
        )

    data = {
        feature: transaction[feature]
        for feature in RANDOM_FOREST_FEATURES
    }

    dataframe = pd.DataFrame(
        [data]
    )

    probability = float(
        model.predict_proba(
            dataframe
        )[0][1]
    )

    if probability < 0.0:
        probability = 0.0

    if probability > 1.0:
        probability = 1.0

    return probability


def calculate_final_risk_score(
    random_forest_score: float,
    river_score: float,
) -> float:

    final_score = (
        (
            random_forest_score
            * RANDOM_FOREST_WEIGHT
        )
        +
        (
            river_score
            * RIVER_WEIGHT
        )
    )

    return max(
        0.0,
        min(
            1.0,
            float(final_score),
        ),
    )


def make_final_decision(
    final_risk_score: float,
) -> str:

    if final_risk_score < LEGITIMATE_THRESHOLD:
        return "LEGITIMATE"

    if final_risk_score < FRAUD_THRESHOLD:
        return "SUSPICIOUS"

    return "FRAUD"


def generate_message(
    decision: str,
) -> str:

    if decision == "FRAUD":
        return (
            "WARNING: Transaction classified "
            "as FRAUD by the final risk engine."
        )

    if decision == "SUSPICIOUS":
        return (
            "Transaction classified as SUSPICIOUS "
            "and requires additional verification."
        )

    return (
        "Transaction classified as LEGITIMATE."
    )


def evaluate_transaction(
    transaction: dict,
    river_features: dict,
) -> dict:

    random_forest_model = (
        load_random_forest_model()
    )

    river_model = load_river_model()

    random_forest_score = (
        calculate_random_forest_score(
            model=random_forest_model,
            transaction=transaction,
        )
    )

    river_score = calculate_river_score(
        model=river_model,
        river_features=river_features,
    )

    final_risk_score = (
        calculate_final_risk_score(
            random_forest_score=(
                random_forest_score
            ),
            river_score=river_score,
        )
    )

    decision = make_final_decision(
        final_risk_score
    )

    message = generate_message(
        decision
    )

    return {
        "random_forest_score": round(
            random_forest_score,
            6,
        ),
        "random_forest_percentage": round(
            random_forest_score * 100,
            2,
        ),
        "river_anomaly_score": round(
            river_score,
            6,
        ),
        "river_anomaly_percentage": round(
            river_score * 100,
            2,
        ),
        "random_forest_weight": (
            RANDOM_FOREST_WEIGHT
        ),
        "river_weight": (
            RIVER_WEIGHT
        ),
        "final_risk_score": round(
            final_risk_score,
            6,
        ),
        "final_risk_percentage": round(
            final_risk_score * 100,
            2,
        ),
        "decision": decision,
        "is_fraud": decision == "FRAUD",
        "is_suspicious": (
            decision == "SUSPICIOUS"
        ),
        "message": message,
    }


def run_real_transaction_test():

    print("=" * 60)
    print("FINAL FRAUD DECISION ENGINE")
    print("=" * 60)

    print()
    print("Random Forest Model:")
    print(
        RANDOM_FOREST_MODEL_PATH
    )

    print()
    print("River Model:")
    print(
        RIVER_MODEL_PATH
    )

    random_forest_model = (
        load_random_forest_model()
    )

    river_model = load_river_model()

    print()
    print(
        "Random Forest Model Loaded Successfully"
    )

    print(
        "Random Forest Model Type:",
        type(
            random_forest_model
        ).__name__,
    )

    print()
    print(
        "River Model Loaded Successfully"
    )

    print(
        "River Model Type:",
        type(
            river_model
        ).__name__,
    )

    transaction = {

        "cc_num":
            "1234567890123456",

        "merchant":
            "fraud_Rippin, Kub and Mann",

        "category":
            "misc_net",

        "city":
            "Hyderabad",

        "state":
            "AP",

        "gender":
            "M",

        "job":
            "Software Engineer",

        "amount":
            5000.0,

        "zip":
            500001,

        "lat":
            17.385,

        "long":
            78.4867,

        "city_pop":
            1000000,

        "customer_age":
            22,
    }

    river_features = {

        "transaction_frequency_1h":
            0.0,

        "transaction_frequency_24h":
            2.0,

        "average_transaction_amount":
            1275.474078,

        "amount_deviation":
            3724.525922,

        "distance_from_usual_location":
            0.000053,

        "new_merchant_indicator":
            0.0,

        "new_city_indicator":
            0.0,

        "new_device_indicator":
            0.0,

        "time_since_previous_transaction":
            23400.0,
    }

    print()
    print("=" * 60)
    print("TEST TRANSACTION")
    print("=" * 60)

    print()
    print(
        "Card Number       :",
        transaction["cc_num"],
    )

    print(
        "Merchant          :",
        transaction["merchant"],
    )

    print(
        "Category          :",
        transaction["category"],
    )

    print(
        "City              :",
        transaction["city"],
    )

    print(
        "Amount            :",
        transaction["amount"],
    )

    print()
    print("=" * 60)
    print("MODEL PREDICTIONS")
    print("=" * 60)

    random_forest_score = (
        calculate_random_forest_score(
            model=random_forest_model,
            transaction=transaction,
        )
    )

    river_score = calculate_river_score(
        model=river_model,
        river_features=river_features,
    )

    print()
    print(
        "Random Forest Fraud Probability :",
        round(
            random_forest_score,
            6,
        ),
    )

    print(
        "Random Forest Fraud Percentage  :",
        f"{random_forest_score * 100:.2f}%",
    )

    print()
    print(
        "River Anomaly Score             :",
        round(
            river_score,
            6,
        ),
    )

    print(
        "River Anomaly Percentage        :",
        f"{river_score * 100:.2f}%",
    )

    final_risk_score = (
        calculate_final_risk_score(
            random_forest_score=(
                random_forest_score
            ),
            river_score=river_score,
        )
    )

    decision = make_final_decision(
        final_risk_score
    )

    message = generate_message(
        decision
    )

    print()
    print("=" * 60)
    print("FINAL RISK DECISION")
    print("=" * 60)

    print()
    print(
        "Random Forest Weight :",
        f"{RANDOM_FOREST_WEIGHT * 100:.0f}%",
    )

    print(
        "River Weight         :",
        f"{RIVER_WEIGHT * 100:.0f}%",
    )

    print()
    print(
        "Final Risk Score     :",
        round(
            final_risk_score,
            6,
        ),
    )

    print(
        "Final Risk Percentage:",
        f"{final_risk_score * 100:.2f}%",
    )

    print(
        "Final Decision       :",
        decision,
    )

    print()
    print("Message:")
    print(message)

    print()
    print("=" * 60)
    print(
        "FINAL FRAUD DECISION COMPLETED"
    )
    print("=" * 60)

    return {
        "random_forest_score": (
            random_forest_score
        ),
        "river_score": river_score,
        "final_risk_score": (
            final_risk_score
        ),
        "decision": decision,
        "is_fraud": decision == "FRAUD",
        "message": message,
    }


def main():

    run_real_transaction_test()


if __name__ == "__main__":
    main()