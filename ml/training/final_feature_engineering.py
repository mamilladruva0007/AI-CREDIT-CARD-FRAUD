from pathlib import Path

import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

TRAIN_INPUT = MODEL_DIR / "train_features.pkl"
TEST_INPUT = MODEL_DIR / "test_features.pkl"

TRAIN_OUTPUT = MODEL_DIR / "final_train_features.pkl"
TEST_OUTPUT = MODEL_DIR / "final_test_features.pkl"


BASE_FEATURES = [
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


ALL_FEATURES = BASE_FEATURES + BEHAVIORAL_FEATURES

TARGET = "is_fraud"


class FinalFeatureEngineering:

    @staticmethod
    def validate_features(df: pd.DataFrame):

        required_columns = ALL_FEATURES + [TARGET]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                "Missing required features: "
                + ", ".join(missing_columns)
            )

    @staticmethod
    def process(df: pd.DataFrame) -> pd.DataFrame:

        print("Preparing final ML features...")

        df = df.copy()

        FinalFeatureEngineering.validate_features(df)

        df[TARGET] = pd.to_numeric(
            df[TARGET],
            errors="coerce"
        )

        if df[TARGET].isna().any():
            raise ValueError(
                "is_fraud contains missing or invalid values."
            )

        if not df[TARGET].isin([0, 1]).all():
            raise ValueError(
                "is_fraud must contain only 0 or 1."
            )

        numeric_features = [
            "amount",
            "zip",
            "lat",
            "long",
            "city_pop",
            "customer_age",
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

        for column in numeric_features:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        categorical_features = [
            "cc_num",
            "merchant",
            "category",
            "city",
            "state",
            "gender",
            "job",
        ]

        for column in categorical_features:

            df[column] = df[column].astype(str)

        invalid_rows = df[ALL_FEATURES].isna().all(axis=1)

        if invalid_rows.any():

            raise ValueError(
                "Rows containing no usable feature values were found."
            )

        final_columns = ALL_FEATURES + [TARGET]

        final_df = df[final_columns].copy()

        print(
            "Base Feature Count      :",
            len(BASE_FEATURES)
        )

        print(
            "Behavioral Feature Count:",
            len(BEHAVIORAL_FEATURES)
        )

        print(
            "Total ML Feature Count  :",
            len(ALL_FEATURES)
        )

        print(
            "Final Dataset Shape      :",
            final_df.shape
        )

        return final_df

    @staticmethod
    def process_file(
        input_file: Path,
        output_file: Path
    ):

        print("=" * 70)

        print(
            f"Processing: {input_file.name}"
        )

        print("=" * 70)

        if not input_file.exists():

            raise FileNotFoundError(
                f"Input file not found: {input_file}"
            )

        df = joblib.load(input_file)

        print(
            "Original Shape:",
            df.shape
        )

        final_df = FinalFeatureEngineering.process(df)

        output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        joblib.dump(
            final_df,
            output_file
        )

        print(
            "Saved:",
            output_file
        )

        print()


def main():

    processor = FinalFeatureEngineering()

    processor.process_file(
        TRAIN_INPUT,
        TRAIN_OUTPUT
    )

    processor.process_file(
        TEST_INPUT,
        TEST_OUTPUT
    )

    print("=" * 70)

    print(
        "FINAL FEATURE ENGINEERING COMPLETED"
    )

    print("=" * 70)

    print()

    print(
        "Training File:",
        TRAIN_OUTPUT
    )

    print(
        "Testing File :",
        TEST_OUTPUT
    )

    print()

    print(
        "Total ML Features:",
        len(ALL_FEATURES)
    )

    print()

    for index, feature in enumerate(
        ALL_FEATURES,
        start=1
    ):

        print(
            f"{index:02d}. {feature}"
        )


if __name__ == "__main__":
    main()