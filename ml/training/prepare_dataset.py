from pathlib import Path
from datetime import datetime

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
    "cc_num",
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

TARGET = "is_fraud"

FEATURES = CATEGORICAL_FEATURES + NUMERICAL_FEATURES


def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:

    print("Processing dataframe...")

    df = df.copy()

    if "amt" in df.columns and "amount" not in df.columns:
        df = df.rename(
            columns={
                "amt": "amount"
            }
        )

    required_source_columns = [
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
        "is_fraud",
    ]

    missing_source_columns = [
        column
        for column in required_source_columns
        if column not in df.columns
    ]

    if missing_source_columns:
        raise ValueError(
            "Required dataset columns are missing: "
            + ", ".join(missing_source_columns)
        )

    if "customer_age" not in df.columns:

        if "dob" not in df.columns:
            raise ValueError(
                "customer_age and dob are both missing. "
                "Customer age cannot be calculated."
            )

        dob = pd.to_datetime(
            df["dob"],
            errors="coerce"
        )

        if dob.isna().any():
            raise ValueError(
                "Invalid or missing DOB values found in dataset."
            )

        transaction_date = None

        if "trans_date_trans_time" in df.columns:

            transaction_date = pd.to_datetime(
                df["trans_date_trans_time"],
                errors="coerce"
            )

            if transaction_date.isna().any():
                raise ValueError(
                    "Invalid or missing transaction date/time values found."
                )

        if transaction_date is not None:

            df["customer_age"] = (
                (
                    transaction_date - dob
                ).dt.days / 365.25
            ).round().astype(int)

        else:

            current_year = datetime.now().year

            df["customer_age"] = (
                current_year - dob.dt.year
            )

    df["cc_num"] = df["cc_num"].astype(str)

    df["merchant"] = df["merchant"].astype(str)

    df["category"] = df["category"].astype(str)

    df["city"] = df["city"].astype(str)

    df["state"] = df["state"].astype(str)

    df["gender"] = df["gender"].astype(str)

    df["job"] = df["job"].astype(str)

    numeric_columns = [
        "amount",
        "zip",
        "lat",
        "long",
        "city_pop",
        "customer_age",
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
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
            "Rows containing no usable ML feature values were found."
        )

    final_columns = FEATURES + [TARGET]

    df = df[final_columns]

    print(
        "Final ML Feature Count :",
        len(FEATURES)
    )

    print(
        "ML Features            :",
        FEATURES
    )

    return df


def prepare_dataset():

    print("=" * 60)
    print("Loading datasets...")
    print("=" * 60)

    if not TRAIN_FILE.exists():
        raise FileNotFoundError(
            f"Training dataset not found: {TRAIN_FILE}"
        )

    if not TEST_FILE.exists():
        raise FileNotFoundError(
            f"Testing dataset not found: {TEST_FILE}"
        )

    train_df = pd.read_csv(TRAIN_FILE)

    test_df = pd.read_csv(TEST_FILE)

    print(
        "Train Shape :",
        train_df.shape
    )

    print(
        "Test Shape  :",
        test_df.shape
    )

    train_df = prepare_dataframe(
        train_df
    )

    test_df = prepare_dataframe(
        test_df
    )

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        train_df,
        TRAIN_OUTPUT
    )

    joblib.dump(
        test_df,
        TEST_OUTPUT
    )

    print("=" * 60)
    print("Datasets Converted Successfully")
    print("=" * 60)

    print(
        f"Saved -> {TRAIN_OUTPUT}"
    )

    print(
        f"Saved -> {TEST_OUTPUT}"
    )

    print()

    print(
        "Train Features:",
        train_df.shape
    )

    print(
        "Test Features:",
        test_df.shape
    )

    print()

    print(
        train_df.head()
    )


if __name__ == "__main__":

    prepare_dataset()