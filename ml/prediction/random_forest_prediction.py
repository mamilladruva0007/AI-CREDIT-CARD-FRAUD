from __future__ import annotations

from pathlib import Path

import joblib


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "random_forest_fraud.pkl"


FEATURES = [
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


def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Random Forest model not found: {MODEL_PATH}. "
            "Run Random Forest training first."
        )

    if MODEL_PATH.stat().st_size == 0:

        raise ValueError(
            f"Random Forest model is empty: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def predict_transaction(
    model,
    transaction: dict,
) -> dict:

    missing_features = [
        feature
        for feature in FEATURES
        if feature not in transaction
    ]

    if missing_features:

        raise ValueError(
            "Missing transaction features: "
            + ", ".join(missing_features)
        )

    transaction_data = {
        feature: transaction[feature]
        for feature in FEATURES
    }

    import pandas as pd

    transaction_df = pd.DataFrame(
        [transaction_data]
    )

    prediction = int(
        model.predict(
            transaction_df
        )[0]
    )

    probability = float(
        model.predict_proba(
            transaction_df
        )[0][1]
    )

    is_fraud = prediction == 1

    decision = (
        "FRAUD"
        if is_fraud
        else "LEGITIMATE"
    )

    message = (
        "WARNING: Transaction classified as FRAUD."
        if is_fraud
        else
        "Transaction classified as LEGITIMATE."
    )

    return {
        "is_fraud": bool(is_fraud),
        "prediction": prediction,
        "fraud_probability": round(
            probability,
            6,
        ),
        "fraud_percentage": round(
            probability * 100,
            2,
        ),
        "decision": decision,
        "message": message,
    }


def run_real_transaction_test():

    print("=" * 60)
    print("RANDOM FOREST FRAUD PREDICTION")
    print("=" * 60)

    print()
    print(
        "Model Path:",
        MODEL_PATH,
    )

    model = load_model()

    print(
        "Random Forest Model Loaded Successfully"
    )

    print()
    print(
        "Model Type:",
        type(model).__name__,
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

    print()
    print("Expected Features:")
    print("-" * 60)

    for index, feature in enumerate(
        FEATURES,
        start=1,
    ):

        print(
            f"{index:02d}. {feature}"
        )

    print()
    print("Test Transaction")
    print("-" * 60)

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
        "State             :",
        transaction["state"],
    )

    print(
        "Gender            :",
        transaction["gender"],
    )

    print(
        "Job               :",
        transaction["job"],
    )

    print(
        "Amount            :",
        transaction["amount"],
    )

    print(
        "ZIP               :",
        transaction["zip"],
    )

    print(
        "Latitude          :",
        transaction["lat"],
    )

    print(
        "Longitude         :",
        transaction["long"],
    )

    print(
        "City Population   :",
        transaction["city_pop"],
    )

    print(
        "Customer Age      :",
        transaction["customer_age"],
    )

    print()
    print("Running prediction...")

    result = predict_transaction(
        model=model,
        transaction=transaction,
    )

    print()
    print("=" * 60)
    print("PREDICTION RESULT")
    print("=" * 60)

    print()
    print(
        "Is Fraud          :",
        result["is_fraud"],
    )

    print(
        "Prediction        :",
        result["prediction"],
    )

    print(
        "Fraud Probability :",
        result["fraud_probability"],
    )

    print(
        "Fraud Percentage  :",
        f'{result["fraud_percentage"]:.2f}%',
    )

    print(
        "Decision          :",
        result["decision"],
    )

    print()
    print("Message:")
    print(
        result["message"]
    )

    print()
    print("=" * 60)
    print(
        "RANDOM FOREST PREDICTION COMPLETED"
    )
    print("=" * 60)

    return result


def main():

    print("=" * 60)
    print("RANDOM FOREST FRAUD DETECTION")
    print("=" * 60)

    print()
    print(
        "Model Path:",
        MODEL_PATH,
    )

    model = load_model()

    print()
    print(
        "Random Forest Model Loaded Successfully"
    )

    print()
    print(
        "Model Type:",
        type(model).__name__,
    )

    print()
    print(
        "Random Forest prediction service is ready."
    )

    print()
    print(
        "Running real transaction test..."
    )

    run_real_transaction_test()


if __name__ == "__main__":
    main()