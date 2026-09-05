
from pathlib import Path

import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "models"

TRAIN_FILE = DATASET_DIR / "fraudTrain.csv"
TEST_FILE = DATASET_DIR / "fraudTest.csv"

TRAIN_OUTPUT = MODEL_DIR / "train_features.pkl"
TEST_OUTPUT = MODEL_DIR / "test_features.pkl"


CATEGORICAL_FEATURES = [
    "merchant",
    "category",
    "city",
    "state",
    "gender",
    "job",
]

NUMERICAL_FEATURES = [
    "amount",
    "zip",
    "lat",
    "long",
    "city_pop",
    "customer_age",
]

BASE_FEATURES = (
    CATEGORICAL_FEATURES
    + NUMERICAL_FEATURES
)

TARGET = "is_fraud"

TRANSACTION_KEYS = [
    "cc_num",
    "transaction_time",
    "trans_num",
]

FEATURES = BASE_FEATURES


class FeatureEngineering:

    @staticmethod
    def process(df: pd.DataFrame) -> pd.DataFrame:

        print("Preparing training features...")

        df = df.copy()

        if "amt" in df.columns and "amount" not in df.columns:
            df = df.rename(
                columns={
                    "amt": "amount"
                }
            )

        required_columns = [
            "cc_num",
            "trans_date_trans_time",
            "trans_num",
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
            "is_fraud",
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                "Required dataset columns are missing: "
                + ", ".join(missing_columns)
            )

        df["transaction_time"] = pd.to_datetime(
            df["trans_date_trans_time"],
            errors="coerce"
        )

        if df["transaction_time"].isna().any():

            invalid_count = int(
                df["transaction_time"].isna().sum()
            )

            raise ValueError(
                "Invalid transaction timestamps found: "
                f"{invalid_count}"
            )

        if df["trans_num"].isna().any():

            raise ValueError(
                "trans_num contains missing values."
            )

        df["cc_num"] = (
            df["cc_num"]
            .astype(str)
            .str.strip()
        )

        df["trans_num"] = (
            df["trans_num"]
            .astype(str)
            .str.strip()
        )

        df["merchant"] = (
            df["merchant"]
            .astype(str)
        )

        df["category"] = (
            df["category"]
            .astype(str)
        )

        df["city"] = (
            df["city"]
            .astype(str)
        )

        df["state"] = (
            df["state"]
            .astype(str)
        )

        df["gender"] = (
            df["gender"]
            .astype(str)
        )

        df["job"] = (
            df["job"]
            .astype(str)
        )

        numeric_columns = [
            "amount",
            "zip",
            "lat",
            "long",
            "city_pop",
        ]

        for column in numeric_columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        if "customer_age" not in df.columns:

            if "dob" not in df.columns:

                raise ValueError(
                    "customer_age cannot be calculated because "
                    "dob is missing."
                )

            dob = pd.to_datetime(
                df["dob"],
                errors="coerce"
            )

            if dob.isna().any():

                raise ValueError(
                    "Invalid or missing values found in dob."
                )

            df["customer_age"] = (
                (
                    df["transaction_time"] - dob
                ).dt.days
                / 365.25
            ).round().astype(int)

        else:

            df["customer_age"] = pd.to_numeric(
                df["customer_age"],
                errors="coerce"
            )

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

        if df[FEATURES].isna().all(axis=1).any():

            raise ValueError(
                "Rows containing no usable ML feature values "
                "were found."
            )

        final_columns = (
            TRANSACTION_KEYS
            + FEATURES
            + [TARGET]
        )

        df = df[final_columns].copy()

        duplicate_mask = df.duplicated(
            subset=TRANSACTION_KEYS,
            keep=False
        )

        duplicate_count = int(
            duplicate_mask.sum()
        )

        if duplicate_count > 0:

            duplicate_keys = int(
                df.loc[
                    duplicate_mask,
                    TRANSACTION_KEYS
                ]
                .drop_duplicates()
                .shape[0]
            )

            print(
                "Warning: Duplicate transaction keys detected:"
            )

            print(
                "Duplicate Rows :",
                duplicate_count
            )

            print(
                "Duplicate Keys :",
                duplicate_keys
            )

            raise ValueError(
                "Duplicate transaction keys detected. "
                "The combination of cc_num, transaction_time "
                "and trans_num must uniquely identify a transaction."
            )

        print(
            "Final ML Feature Count :",
            len(FEATURES)
        )

        print(
            "ML Features             :",
            FEATURES
        )

        print(
            "Transaction Key         :",
            TRANSACTION_KEYS
        )

        print(
            "Final Output Columns    :",
            df.columns.tolist()
        )

        print(
            "Final Shape             :",
            df.shape
        )

        return df

    @staticmethod
    def save(
        input_file: Path,
        output_file: Path
    ):

        print()
        print("=" * 70)
        print(
            f"Processing {input_file.name}"
        )
        print("=" * 70)

        if not input_file.exists():

            raise FileNotFoundError(
                f"Dataset not found: {input_file}"
            )

        df = pd.read_csv(
            input_file
        )

        print(
            "Original Shape :",
            df.shape
        )

        df = FeatureEngineering.process(
            df
        )

        output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        joblib.dump(
            df,
            output_file
        )

        print(
            "Saved          :",
            output_file
        )

        print()


def main():

    FeatureEngineering.save(
        TRAIN_FILE,
        TRAIN_OUTPUT
    )

    FeatureEngineering.save(
        TEST_FILE,
        TEST_OUTPUT
    )

    print("=" * 70)
    print(
        "FEATURE ENGINEERING COMPLETED SUCCESSFULLY"
    )
    print("=" * 70)

    print()

    print(
        "Training Features :",
        TRAIN_OUTPUT
    )

    print(
        "Testing Features  :",
        TEST_OUTPUT
    )

    print()

    print(
        "Base ML Features:"
    )

    for index, feature in enumerate(
        FEATURES,
        start=1
    ):

        print(
            f"{index:02d}. {feature}"
        )

    print()

    print(
        "Transaction Keys:"
    )

    for index, key in enumerate(
        TRANSACTION_KEYS,
        start=1
    ):

        print(
            f"{index:02d}. {key}"
        )


if __name__ == "__main__":
    main()
