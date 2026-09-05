from pathlib import Path

import joblib
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

TRAIN_DATA = MODEL_DIR / "train_final_features.pkl"
TEST_DATA = MODEL_DIR / "test_final_features.pkl"

PREPROCESSOR_PATH = MODEL_DIR / "preprocessor.pkl"

TARGET = "is_fraud"

TRANSACTION_KEYS = [
    "cc_num",
    "transaction_time",
    "trans_num",
]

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

FEATURES = (
    CATEGORICAL_FEATURES
    + NUMERICAL_FEATURES
)


def prepare_data():

    print("=" * 70)
    print("RANDOM FOREST DATA PREPROCESSING")
    print("=" * 70)

    if not TRAIN_DATA.exists():
        raise FileNotFoundError(
            f"Training dataset not found: {TRAIN_DATA}"
        )

    if not TEST_DATA.exists():
        raise FileNotFoundError(
            f"Testing dataset not found: {TEST_DATA}"
        )

    train_df = joblib.load(TRAIN_DATA)
    test_df = joblib.load(TEST_DATA)

    print()
    print("Training File :", TRAIN_DATA)
    print("Testing File  :", TEST_DATA)

    print()
    print("Train Shape :", train_df.shape)
    print("Test Shape  :", test_df.shape)

    required_columns = (
        FEATURES
        + TRANSACTION_KEYS
        + [TARGET]
    )

    missing_train = [
        feature
        for feature in required_columns
        if feature not in train_df.columns
    ]

    missing_test = [
        feature
        for feature in required_columns
        if feature not in test_df.columns
    ]

    if missing_train:
        raise ValueError(
            "Missing columns in training data: "
            + ", ".join(missing_train)
        )

    if missing_test:
        raise ValueError(
            "Missing columns in testing data: "
            + ", ".join(missing_test)
        )

    X_train = train_df[FEATURES].copy()
    y_train = train_df[TARGET].copy()

    X_test = test_df[FEATURES].copy()
    y_test = test_df[TARGET].copy()

    print()
    print("=" * 70)
    print("ML FEATURE CONFIGURATION")
    print("=" * 70)

    print()
    print(
        "Total Model Features :",
        len(FEATURES)
    )

    print(
        "Categorical Features :",
        len(CATEGORICAL_FEATURES)
    )

    print(
        "Numerical Features   :",
        len(NUMERICAL_FEATURES)
    )

    print()
    print("Transaction Keys:")

    for index, feature in enumerate(
        TRANSACTION_KEYS,
        start=1
    ):
        print(
            f"{index:02d}. {feature}"
        )

    print()
    print("Categorical Features:")

    for index, feature in enumerate(
        CATEGORICAL_FEATURES,
        start=1
    ):
        print(
            f"{index:02d}. {feature}"
        )

    print()
    print("Numerical Features:")

    for index, feature in enumerate(
        NUMERICAL_FEATURES,
        start=1
    ):
        print(
            f"{index:02d}. {feature}"
        )

    print()
    print("=" * 70)
    print("TARGET DISTRIBUTION")
    print("=" * 70)

    print()
    print("Training:")

    print(
        y_train.value_counts()
        .sort_index()
    )

    print()
    print("Testing:")

    print(
        y_test.value_counts()
        .sort_index()
    )

    numeric_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="median"
                ),
            ),
            (
                "scaler",
                StandardScaler(),
            ),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="most_frequent"
                ),
            ),
            (
                "encoder",
                OneHotEncoder(
                    handle_unknown="ignore"
                ),
            ),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "num",
                numeric_pipeline,
                NUMERICAL_FEATURES,
            ),
            (
                "cat",
                categorical_pipeline,
                CATEGORICAL_FEATURES,
            ),
        ]
    )

    print()
    print("=" * 70)
    print("FITTING PREPROCESSOR")
    print("=" * 70)

    print()
    print("Fitting on training data...")

    X_train_processed = (
        preprocessor.fit_transform(
            X_train
        )
    )

    print(
        "Transforming testing data..."
    )

    X_test_processed = (
        preprocessor.transform(
            X_test
        )
    )

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        preprocessor,
        PREPROCESSOR_PATH
    )

    print()
    print("=" * 70)
    print("PREPROCESSOR SAVED SUCCESSFULLY")
    print("=" * 70)

    print()
    print(
        f"Saved -> {PREPROCESSOR_PATH}"
    )

    print()
    print("=" * 70)
    print("PREPROCESSING SUMMARY")
    print("=" * 70)

    print()
    print(
        "Raw Training Shape       :",
        X_train.shape
    )

    print(
        "Processed Training Shape :",
        X_train_processed.shape
    )

    print()
    print(
        "Raw Testing Shape        :",
        X_test.shape
    )

    print(
        "Processed Testing Shape  :",
        X_test_processed.shape
    )

    print()
    print(
        "Training Target Shape    :",
        y_train.shape
    )

    print(
        "Testing Target Shape     :",
        y_test.shape
    )

    print()
    print("Random Forest Features:")

    for index, feature in enumerate(
        FEATURES,
        start=1
    ):
        print(
            f"{index:02d}. {feature}"
        )

    print()
    print("Excluded from Random Forest:")

    print(
        "- transaction_frequency_1h"
    )
    print(
        "- transaction_frequency_24h"
    )
    print(
        "- average_transaction_amount"
    )
    print(
        "- amount_deviation"
    )
    print(
        "- distance_from_usual_location"
    )
    print(
        "- new_merchant_indicator"
    )
    print(
        "- new_city_indicator"
    )
    print(
        "- new_device_indicator"
    )
    print(
        "- time_since_previous_transaction"
    )

    print()
    print(
        "These behavioral features are reserved "
        "for SQL-backed Isolation Forest detection."
    )

    print()
    print("Transaction identifiers:")

    print("cc_num")
    print("transaction_time")
    print("trans_num")

    print()
    print(
        "Transaction identifiers are preserved "
        "in the datasets"
    )

    print(
        "but are NOT passed directly to the "
        "Random Forest model."
    )

    return (
        (
            X_train_processed,
            X_test_processed,
            y_train,
            y_test,
        ),
        preprocessor,
    )


if __name__ == "__main__":

    prepare_data()

    print()
    print("=" * 70)
    print(
        "PREPROCESSING COMPLETED SUCCESSFULLY"
    )
    print("=" * 70)