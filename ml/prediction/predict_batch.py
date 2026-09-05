from __future__ import annotations

from pathlib import Path

import pandas as pd

from ml.prediction.predict_single import predict_transaction


REQUIRED_FEATURES = [
    "cc_num",
    "merchant",
    "category",
    "amount",
    "city",
    "state",
    "zip",
    "lat",
    "long",
    "gender",
    "job",
    "city_pop",
    "customer_age",
]


def predict_batch(
    csv_path: str,
) -> pd.DataFrame:

    csv_file = Path(csv_path)

    if not csv_file.exists():
        raise FileNotFoundError(
            f"Batch input file not found: {csv_file}"
        )

    print()
    print(
        f"Loading batch file: {csv_file}"
    )

    df = pd.read_csv(csv_file)

    if df.empty:
        raise ValueError(
            "Batch input file is empty."
        )

    print(
        f"Transactions loaded: {len(df)}"
    )

    missing_features = [
        feature
        for feature in REQUIRED_FEATURES
        if feature not in df.columns
    ]

    if missing_features:
        raise ValueError(
            "Missing required ML features: "
            + ", ".join(missing_features)
        )

    rows = []

    for index, row in df.iterrows():

        try:

            result = predict_transaction(
                cc_num=str(
                    row["cc_num"]
                ),
                merchant=str(
                    row["merchant"]
                ),
                category=str(
                    row["category"]
                ),
                amount=float(
                    row["amount"]
                ),
                city=str(
                    row["city"]
                ),
                state=str(
                    row["state"]
                ),
                zip=float(
                    row["zip"]
                ),
                lat=float(
                    row["lat"]
                ),
                long=float(
                    row["long"]
                ),
                gender=str(
                    row["gender"]
                ),
                job=str(
                    row["job"]
                ),
                city_pop=float(
                    row["city_pop"]
                ),
                customer_age=float(
                    row["customer_age"]
                ),
            )

            rows.append(result)

            print(
                f"Processed transaction "
                f"{index + 1}/{len(df)}"
            )

        except Exception as error:

            raise RuntimeError(
                f"Prediction failed for row "
                f"{index}: {error}"
            ) from error

    prediction_df = pd.DataFrame(
        rows
    )

    results = pd.concat(
        [
            df.reset_index(
                drop=True
            ),
            prediction_df.reset_index(
                drop=True
            ),
        ],
        axis=1,
    )

    return results


def main():

    print("=" * 70)
    print("BATCH FRAUD PREDICTION")
    print("=" * 70)

    input_file = (
        "ml/dataset/batch_test.csv"
    )

    output_file = (
        "ml/dataset/batch_predictions.csv"
    )

    results = predict_batch(
        input_file
    )

    print()
    print("=" * 70)
    print("TRANSACTION RISK RESULTS")
    print("=" * 70)

    display_columns = [
        "cc_num",
        "merchant",
        "category",
        "amount",
        "fraud_probability",
        "anomaly_score",
        "is_anomaly",
        "risk_score",
        "is_fraud",
    ]

    available_columns = [
        column
        for column in display_columns
        if column in results.columns
    ]

    summary = results[
        available_columns
    ].copy()

    if "fraud_probability" in summary.columns:

        summary[
            "fraud_probability"
        ] = (
            summary[
                "fraud_probability"
            ]
            .astype(float)
            .round(4)
        )

    if "anomaly_score" in summary.columns:

        summary[
            "anomaly_score"
        ] = (
            summary[
                "anomaly_score"
            ]
            .astype(float)
            .round(4)
        )

    if "risk_score" in summary.columns:

        summary[
            "risk_score"
        ] = (
            summary[
                "risk_score"
            ]
            .astype(float)
            .round(2)
        )

    print()

    print(
        summary.to_string(
            index=False
        )
    )

    print()
    print("=" * 70)
    print("BATCH SUMMARY")
    print("=" * 70)

    total_transactions = len(
        results
    )

    fraud_count = int(
        results["is_fraud"].sum()
    )

    safe_count = (
        total_transactions
        - fraud_count
    )

    print(
        f"Total Transactions : "
        f"{total_transactions}"
    )

    print(
        f"Fraud Predictions   : "
        f"{fraud_count}"
    )

    print(
        f"Safe Predictions    : "
        f"{safe_count}"
    )

    if total_transactions > 0:

        fraud_percentage = (
            fraud_count
            / total_transactions
        ) * 100

        print(
            f"Fraud Percentage    : "
            f"{fraud_percentage:.2f}%"
        )

    results.to_csv(
        output_file,
        index=False,
    )

    print()
    print("=" * 70)
    print("BATCH PREDICTION COMPLETED")
    print("=" * 70)

    print(
        f"Saved -> {output_file}"
    )

    print()
    print(
        f"Output Columns : "
        f"{len(results.columns)}"
    )


if __name__ == "__main__":
    main()