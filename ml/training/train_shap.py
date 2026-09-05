from __future__ import annotations

from pathlib import Path

import joblib


# ==========================================================
# PATHS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "random_forest_fraud.pkl"

SHAP_PATH = MODEL_DIR / "shap_explainer.pkl"


# ==========================================================
# LOAD RANDOM FOREST PIPELINE
# ==========================================================

def load_model():

    print("=" * 70)
    print("LOADING RANDOM FOREST MODEL")
    print("=" * 70)

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Random Forest model not found:\n{MODEL_PATH}"
        )

    model = joblib.load(
        MODEL_PATH
    )

    print()
    print("Model loaded successfully.")
    print()
    print("Model type:")
    print(type(model))

    return model


# ==========================================================
# EXTRACT PREPROCESSOR AND CLASSIFIER
# ==========================================================

def extract_pipeline_components(
    model
):

    print()
    print("=" * 70)
    print("INSPECTING RANDOM FOREST MODEL")
    print("=" * 70)

    if not hasattr(
        model,
        "named_steps"
    ):

        raise TypeError(
            "The Random Forest model is not a sklearn Pipeline."
        )


    print()
    print("Pipeline steps:")

    for name, step in model.named_steps.items():

        print(
            f" - {name}: {type(step)}"
        )


    if "preprocessor" not in model.named_steps:

        raise ValueError(
            "Pipeline does not contain a 'preprocessor' step."
        )


    if "classifier" not in model.named_steps:

        raise ValueError(
            "Pipeline does not contain a 'classifier' step."
        )


    preprocessor = (
        model.named_steps[
            "preprocessor"
        ]
    )


    classifier = (
        model.named_steps[
            "classifier"
        ]
    )


    print()
    print("Preprocessor:")
    print(
        type(preprocessor)
    )


    print()
    print("Classifier:")
    print(
        type(classifier)
    )


    if not hasattr(
        classifier,
        "predict_proba"
    ):

        raise TypeError(
            "Random Forest classifier does not support predict_proba()."
        )


    return (
        preprocessor,
        classifier
    )


# ==========================================================
# CREATE SHAP EXPLAINER
# ==========================================================

def create_shap_explainer(
    classifier
):

    print()
    print("=" * 70)
    print("CREATING SHAP TREE EXPLAINER")
    print("=" * 70)


    try:

        import shap

    except ImportError as exc:

        raise ImportError(
            "SHAP is not installed. Run: pip install shap"
        ) from exc


    print()
    print(
        "SHAP version:",
        shap.__version__
    )


    print()
    print(
        "Creating TreeExplainer using Random Forest classifier..."
    )


    explainer = (
        shap.TreeExplainer(
            classifier
        )
    )


    print()
    print(
        "TreeExplainer created successfully."
    )


    return explainer


# ==========================================================
# SAVE SHAP EXPLAINER
# ==========================================================

def save_explainer(
    explainer
):

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    joblib.dump(
        explainer,
        SHAP_PATH
    )


    print()
    print("=" * 70)
    print("SHAP EXPLAINER SAVED")
    print("=" * 70)


    print()
    print(
        f"Saved to:"
    )


    print(
        SHAP_PATH
    )


# ==========================================================
# VERIFY SAVED EXPLAINER
# ==========================================================

def verify_explainer():

    print()
    print("=" * 70)
    print("VERIFYING SHAP EXPLAINER")
    print("=" * 70)


    if not SHAP_PATH.exists():

        raise FileNotFoundError(
            f"SHAP explainer was not created:\n{SHAP_PATH}"
        )


    if SHAP_PATH.stat().st_size == 0:

        raise ValueError(
            "SHAP explainer file is empty."
        )


    print()
    print(
        "SHAP file exists."
    )


    print(
        f"Size: {SHAP_PATH.stat().st_size:,} bytes"
    )


    loaded_explainer = (
        joblib.load(
            SHAP_PATH
        )
    )


    print()
    print(
        "Loaded SHAP object:"
    )


    print(
        type(
            loaded_explainer
        )
    )


    print()
    print(
        "SHAP explainer verification successful."
    )


# ==========================================================
# MAIN TRAINING FUNCTION
# ==========================================================

def train():

    print()
    print("=" * 70)
    print("SECUREGUARD AI - SHAP EXPLAINER TRAINING")
    print("=" * 70)


    # ======================================================
    # LOAD PIPELINE
    # ======================================================

    pipeline = (
        load_model()
    )


    # ======================================================
    # EXTRACT COMPONENTS
    # ======================================================

    (
        preprocessor,
        classifier
    ) = (
        extract_pipeline_components(
            pipeline
        )
    )


    # ======================================================
    # PREPROCESSOR INFORMATION
    # ======================================================

    print()
    print("=" * 70)
    print("PREPROCESSOR INFORMATION")
    print("=" * 70)


    if hasattr(
        preprocessor,
        "transformers_"
    ):

        print()

        print(
            "Transformers:"
        )

        for (
            name,
            transformer,
            columns
        ) in preprocessor.transformers_:

            print()
            print(
                f"Name: {name}"
            )

            print(
                f"Columns: {columns}"
            )


    # ======================================================
    # RANDOM FOREST INFORMATION
    # ======================================================

    print()
    print("=" * 70)
    print("RANDOM FOREST INFORMATION")
    print("=" * 70)


    print()
    print(
        "Number of trees:",
        getattr(
            classifier,
            "n_estimators",
            "N/A"
        )
    )


    print(
        "Random state:",
        getattr(
            classifier,
            "random_state",
            "N/A"
        )
    )


    print(
        "Classes:",
        getattr(
            classifier,
            "classes_",
            "N/A"
        )
    )


    print(
        "Number of input features:",
        getattr(
            classifier,
            "n_features_in_",
            "N/A"
        )
    )


    # ======================================================
    # CREATE SHAP
    # ======================================================

    explainer = (
        create_shap_explainer(
            classifier
        )
    )


    # ======================================================
    # SAVE
    # ======================================================

    save_explainer(
        explainer
    )


    # ======================================================
    # VERIFY
    # ======================================================

    verify_explainer()


    # ======================================================
    # COMPLETE
    # ======================================================

    print()
    print("=" * 70)
    print("SHAP TRAINING COMPLETED SUCCESSFULLY")
    print("=" * 70)


    print()
    print(
        "Random Forest:"
    )

    print(
        "Pipeline preprocessor preserved"
    )


    print()
    print(
        "SHAP:"
    )

    print(
        "TreeExplainer created for classifier"
    )


    print()
    print(
        "Output:"
    )

    print(
        SHAP_PATH
    )


    print()
    print("=" * 70)


# ==========================================================
# MAIN
# ==========================================================

if __name__ == "__main__":

    try:

        train()

    except Exception as exc:

        print()
        print("=" * 70)
        print("SHAP TRAINING FAILED")
        print("=" * 70)

        print()
        print(
            type(exc).__name__
        )

        print(
            str(exc)
        )

        print()

        raise