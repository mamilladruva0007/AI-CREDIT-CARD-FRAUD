from pathlib import Path

import joblib

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)

from preprocess import prepare_data


# ==========================================================
# Paths
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "random_forest.pkl"


# ==========================================================
# Evaluate Model
# ==========================================================

def evaluate():

    print("=" * 60)
    print("Loading Test Data")
    print("=" * 60)

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ), _ = prepare_data()

    print("=" * 60)
    print("Loading Random Forest Model")
    print("=" * 60)

    model = joblib.load(
        MODEL_PATH
    )

    print("Running Predictions...")

    predictions = model.predict(
        X_test
    )

    probabilities = model.predict_proba(
        X_test
    )[:, 1]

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

    roc_auc = roc_auc_score(
        y_test,
        probabilities,
    )

    print()
    print("=" * 60)
    print("MODEL EVALUATION")
    print("=" * 60)

    print(f"Accuracy  : {accuracy:.4f}")
    print(f"Precision : {precision:.4f}")
    print(f"Recall    : {recall:.4f}")
    print(f"F1 Score  : {f1:.4f}")
    print(f"ROC AUC   : {roc_auc:.4f}")

    print()
    print("=" * 60)
    print("Classification Report")
    print("=" * 60)

    print(

        classification_report(

            y_test,

            predictions,

            digits=4,

            zero_division=0,

        )

    )

    print()
    print("=" * 60)
    print("Confusion Matrix")
    print("=" * 60)

    print(

        confusion_matrix(

            y_test,

            predictions,

        )

    )

    return {

        "accuracy": accuracy,

        "precision": precision,

        "recall": recall,

        "f1": f1,

        "roc_auc": roc_auc,

    }


# ==========================================================
# Main
# ==========================================================

if __name__ == "__main__":

    evaluate()

    print()
    print("=" * 60)
    print("Evaluation Completed Successfully")
    print("=" * 60)