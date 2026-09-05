from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)
from sklearn.preprocessing import OneHotEncoder


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

TRAIN_FILE = MODEL_DIR / "train_features.pkl"
TEST_FILE = MODEL_DIR / "test_features.pkl"

MODEL_PATH = MODEL_DIR / "random_forest.pkl"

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

FEATURES = (
    CATEGORICAL_FEATURES
    + NUMERICAL_FEATURES
)


def load_datasets():

    print("=" * 60)
    print("LOADING PREPARED CSV DATASETS")
    print("=" * 60)

    if not TRAIN_FILE.exists():

        raise FileNotFoundError(
            f"Training features not found: {TRAIN_FILE}"
        )

    if not TEST_FILE.exists():

        raise FileNotFoundError(
            f"Testing features not found: {TEST_FILE}"
        )

    train_df = joblib.load(
        TRAIN_FILE
    )

    test_df = joblib.load(
        TEST_FILE
    )

    if not isinstance(
        train_df,
        pd.DataFrame,
    ):

        raise TypeError(
            "Training file does not contain a pandas DataFrame."
        )

    if not isinstance(
        test_df,
        pd.DataFrame,
    ):

        raise TypeError(
            "Testing file does not contain a pandas DataFrame."
        )

    print()
    print(
        "Train Shape :",
        train_df.shape,
    )

    print(
        "Test Shape  :",
        test_df.shape,
    )

    return train_df, test_df


def validate_datasets(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
):

    required_columns = (
        FEATURES
        + [TARGET]
    )

    missing_train = [
        column
        for column in required_columns
        if column not in train_df.columns
    ]

    missing_test = [
        column
        for column in required_columns
        if column not in test_df.columns
    ]

    if missing_train:

        raise ValueError(
            "Missing columns in training dataset: "
            + ", ".join(missing_train)
        )

    if missing_test:

        raise ValueError(
            "Missing columns in testing dataset: "
            + ", ".join(missing_test)
        )

    if train_df[TARGET].isna().any():

        raise ValueError(
            "Training target contains missing values."
        )

    if test_df[TARGET].isna().any():

        raise ValueError(
            "Testing target contains missing values."
        )

    if not train_df[TARGET].isin([0, 1]).all():

        raise ValueError(
            "Training target must contain only 0 and 1."
        )

    if not test_df[TARGET].isin([0, 1]).all():

        raise ValueError(
            "Testing target must contain only 0 and 1."
        )


def prepare_features(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
):

    print()
    print("=" * 60)
    print("PREPARING RANDOM FOREST FEATURES")
    print("=" * 60)

    X_train = train_df[
        FEATURES
    ].copy()

    y_train = train_df[
        TARGET
    ].astype(int)

    X_test = test_df[
        FEATURES
    ].copy()

    y_test = test_df[
        TARGET
    ].astype(int)

    for column in CATEGORICAL_FEATURES:

        X_train[column] = (
            X_train[column]
            .fillna("Unknown")
            .astype(str)
        )

        X_test[column] = (
            X_test[column]
            .fillna("Unknown")
            .astype(str)
        )

    for column in NUMERICAL_FEATURES:

        X_train[column] = pd.to_numeric(
            X_train[column],
            errors="coerce",
        )

        X_test[column] = pd.to_numeric(
            X_test[column],
            errors="coerce",
        )

        train_median = (
            X_train[column]
            .median()
        )

        X_train[column] = (
            X_train[column]
            .fillna(train_median)
        )

        X_test[column] = (
            X_test[column]
            .fillna(train_median)
        )

    print()
    print(
        "Training Samples :",
        len(X_train),
    )

    print(
        "Testing Samples  :",
        len(X_test),
    )

    print()
    print(
        "Fraud Distribution - Training"
    )

    print(
        y_train.value_counts()
        .sort_index()
    )

    print()
    print(
        "Fraud Distribution - Testing"
    )

    print(
        y_test.value_counts()
        .sort_index()
    )

    return (
        X_train,
        y_train,
        X_test,
        y_test,
    )


def create_preprocessor():

    encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=True,
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                encoder,
                CATEGORICAL_FEATURES,
            ),
            (
                "numerical",
                "passthrough",
                NUMERICAL_FEATURES,
            ),
        ]
    )

    return preprocessor


def create_model():

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    return model


def train_model(
    X_train,
    y_train,
):

    print()
    print("=" * 60)
    print("TRAINING RANDOM FOREST")
    print("=" * 60)

    preprocessor = create_preprocessor()

    print()
    print(
        "Encoding categorical features..."
    )

    X_train_encoded = (
        preprocessor.fit_transform(
            X_train
        )
    )

    print(
        "Encoded Training Shape :",
        X_train_encoded.shape,
    )

    model = create_model()

    print()
    print(
        "Random Forest Parameters"
    )

    print(
        "Trees              :",
        model.n_estimators,
    )

    print(
        "Max Depth          :",
        model.max_depth,
    )

    print(
        "Min Samples Split  :",
        model.min_samples_split,
    )

    print(
        "Min Samples Leaf   :",
        model.min_samples_leaf,
    )

    print(
        "Class Weight       :",
        model.class_weight,
    )

    print()
    print(
        "Fitting Random Forest..."
    )

    model.fit(
        X_train_encoded,
        y_train,
    )

    print()
    print(
        "Random Forest Training Completed"
    )

    return (
        preprocessor,
        model,
    )


def evaluate_model(
    preprocessor,
    model,
    X_test,
    y_test,
):

    print()
    print("=" * 60)
    print("RANDOM FOREST EVALUATION")
    print("=" * 60)

    X_test_encoded = (
        preprocessor.transform(
            X_test
        )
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
    print(
        "Accuracy  :",
        round(accuracy, 6),
    )

    print(
        "Precision :",
        round(precision, 6),
    )

    print(
        "Recall    :",
        round(recall, 6),
    )

    print(
        "F1 Score  :",
        round(f1, 6),
    )

    print(
        "ROC-AUC   :",
        round(roc_auc, 6),
    )

    print()
    print(
        "Confusion Matrix"
    )

    print(matrix)

    print()
    print(
        "Classification Report"
    )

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

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "roc_auc": roc_auc,
        "confusion_matrix": matrix,
    }


def save_model(
    preprocessor,
    model,
):

    print()
    print("=" * 60)
    print("SAVING RANDOM FOREST MODEL")
    print("=" * 60)

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    model_package = {
        "preprocessor": preprocessor,
        "model": model,
        "features": FEATURES,
        "categorical_features": (
            CATEGORICAL_FEATURES
        ),
        "numerical_features": (
            NUMERICAL_FEATURES
        ),
        "target": TARGET,
        "model_type": "RandomForestClassifier",
        "random_state": 42,
    }

    joblib.dump(
        model_package,
        MODEL_PATH,
    )

    print()
    print(
        f"Saved -> {MODEL_PATH}"
    )


def train():

    print("=" * 60)
    print("RANDOM FOREST FRAUD DETECTION MODEL")
    print("=" * 60)

    train_df, test_df = (
        load_datasets()
    )

    validate_datasets(
        train_df,
        test_df,
    )

    (
        X_train,
        y_train,
        X_test,
        y_test,
    ) = prepare_features(
        train_df,
        test_df,
    )

    (
        preprocessor,
        model,
    ) = train_model(
        X_train,
        y_train,
    )

    metrics = evaluate_model(
        preprocessor,
        model,
        X_test,
        y_test,
    )

    save_model(
        preprocessor,
        model,
    )

    print()
    print("=" * 60)
    print("RANDOM FOREST TRAINING SUMMARY")
    print("=" * 60)

    print()
    print(
        "Training Samples :",
        len(X_train),
    )

    print(
        "Testing Samples  :",
        len(X_test),
    )

    print(
        "Features         :",
        len(FEATURES),
    )

    print(
        "Categorical      :",
        len(CATEGORICAL_FEATURES),
    )

    print(
        "Numerical        :",
        len(NUMERICAL_FEATURES),
    )

    print(
        "Model            :",
        "RandomForestClassifier",
    )

    print(
        "Trees            :",
        model.n_estimators,
    )

    print(
        "Accuracy         :",
        round(
            metrics["accuracy"],
            6,
        ),
    )

    print(
        "Precision        :",
        round(
            metrics["precision"],
            6,
        ),
    )

    print(
        "Recall           :",
        round(
            metrics["recall"],
            6,
        ),
    )

    print(
        "F1 Score         :",
        round(
            metrics["f1_score"],
            6,
        ),
    )

    print(
        "ROC-AUC          :",
        round(
            metrics["roc_auc"],
            6,
        ),
    )

    print(
        "Model Path       :",
        MODEL_PATH,
    )

    print()
    print(
        "Random Forest model trained "
        "using CSV datasets only."
    )

    print()
    print("=" * 60)
    print(
        "RANDOM FOREST TRAINING COMPLETED"
    )
    print("=" * 60)

    return (
        preprocessor,
        model,
    )


if __name__ == "__main__":
    train()