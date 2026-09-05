from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "random_forest.pkl"

TEST_FILE = MODEL_DIR / "test_features.pkl"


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


FEATURES = (
    CATEGORICAL_FEATURES
    + NUMERICAL_FEATURES
)


TARGET = "is_fraud"


def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Random Forest model not found: {MODEL_PATH}"
        )

    package = joblib.load(
        MODEL_PATH
    )

    if not isinstance(
        package,
        dict,
    ):

        raise TypeError(
            "Invalid Random Forest model package."
        )

    if "preprocessor" not in package:

        raise KeyError(
            "Preprocessor missing from model package."
        )

    if "model" not in package:

        raise KeyError(
            "Random Forest model missing from model package."
        )

    return package


def load_test_dataset():

    if not TEST_FILE.exists():

        raise FileNotFoundError(
            f"Test dataset not found: {TEST_FILE}"
        )

    test_df = joblib.load(
        TEST_FILE
    )

    if not isinstance(
        test_df,
        pd.DataFrame,
    ):

        raise TypeError(
            "Test feature file does not contain a DataFrame."
        )

    required_columns = (
        FEATURES
        + [TARGET]
    )

    missing_columns = [
        column
        for column in required_columns
        if column not in test_df.columns
    ]

    if missing_columns:

        raise ValueError(
            "Missing test columns: "
            + ", ".join(missing_columns)
        )

    return test_df


def prepare_test_features(
    test_df: pd.DataFrame,
):

    X_test = test_df[
        FEATURES
    ].copy()

    y_test = test_df[
        TARGET
    ].astype(int)

    for column in CATEGORICAL_FEATURES:

        X_test[column] = (
            X_test[column]
            .fillna("Unknown")
            .astype(str)
        )

    for column in NUMERICAL_FEATURES:

        X_test[column] = pd.to_numeric(
            X_test[column],
            errors="coerce",
        )

        X_test[column] = (
            X_test[column]
            .fillna(0.0)
        )

    return X_test, y_test


def evaluate():

    print("=" * 60)
    print("RANDOM FOREST TESTING & EVALUATION")
    print("=" * 60)

    print()
    print(
        "Loading Random Forest model..."
    )

    package = load_model()

    preprocessor = package[
        "preprocessor"
    ]

    model = package[
        "model"
    ]

    print(
        "Model Loaded Successfully"
    )

    print(
        "Model Type:",
        type(model).__name__,
    )

    print()
    print(
        "Loading CSV test dataset..."
    )

    test_df = load_test_dataset()

    print(
        "Test Dataset Shape:",
        test_df.shape,
    )

    X_test, y_test = (
        prepare_test_features(
            test_df
        )
    )

    print()
    print(
        "Transforming test features..."
    )

    X_test_encoded = (
        preprocessor.transform(
            X_test
        )
    )

    print(
        "Encoded Test Shape:",
        X_test_encoded.shape,
    )

    print()
    print(
        "Running predictions..."
    )

    predictions = model.predict(
        X_test_encoded
    )

    probabilities = (
        model.predict_proba(
            X_test_encoded
        )[:, 1]
    )

    accuracy = accuracy_score(
        y_test,
        predictions,
    )

    precision = precision_score(
        y_test,
        predictions,
        zero_division=0,
    )

    recall = recall_score(
        y_test,
        predictions,
        zero_division=0,
    )

    f1 = f1_score(
        y_test,
        predictions,
        zero_division=0,
    )

    try:

        roc_auc = roc_auc_score(
            y_test,
            probabilities,
        )

    except ValueError:

        roc_auc = 0.0

    matrix = confusion_matrix(
        y_test,
        predictions,
    )

    print()
    print("=" * 60)
    print("MODEL PERFORMANCE")
    print("=" * 60)

    print()
    print(
        f"Accuracy   : {accuracy:.6f}"
    )

    print(
        f"Precision  : {precision:.6f}"
    )

    print(
        f"Recall     : {recall:.6f}"
    )

    print(
        f"F1 Score   : {f1:.6f}"
    )

    print(
        f"ROC-AUC    : {roc_auc:.6f}"
    )

    print()
    print("=" * 60)
    print("CONFUSION MATRIX")
    print("=" * 60)

    print()

    print(
        "                 Predicted"
    )

    print(
        "                 Legitimate  Fraud"
    )

    if matrix.shape == (2, 2):

        print(
            f"Actual Legitimate  "
            f"{matrix[0][0]:10d}  "
            f"{matrix[0][1]:5d}"
        )

        print(
            f"Actual Fraud        "
            f"{matrix[1][0]:10d}  "
            f"{matrix[1][1]:5d}"
        )

    else:

        print(matrix)

    print()
    print("=" * 60)
    print("CLASSIFICATION REPORT")
    print("=" * 60)

    print()

    print(
        classification_report(
            y_test,
            predictions,
            target_names=[
                "Legitimate",
                "Fraud",
            ],
            zero_division=0,
        )
    )

    print()
    print("=" * 60)
    print("TEST DATA SUMMARY")
    print("=" * 60)

    print()
    print(
        "Total Test Transactions :",
        len(y_test),
    )

    print(
        "Actual Legitimate       :",
        int(
            (y_test == 0).sum()
        ),
    )

    print(
        "Actual Fraud            :",
        int(
            (y_test == 1).sum()
        ),
    )

    print(
        "Predicted Legitimate    :",
        int(
            (predictions == 0).sum()
        ),
    )

    print(
        "Predicted Fraud         :",
        int(
            (predictions == 1).sum()
        ),
    )

    print()
    print("=" * 60)
    print("RANDOM FOREST EVALUATION COMPLETED")
    print("=" * 60)

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "roc_auc": roc_auc,
        "confusion_matrix": matrix,
    }


def main():

    evaluate()


if __name__ == "__main__":
    main()