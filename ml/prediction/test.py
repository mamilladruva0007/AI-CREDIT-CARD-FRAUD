from __future__ import annotations

from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
import shap


# ==========================================================
# PROJECT ROOT
# ==========================================================

CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = CURRENT_FILE.parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


MODEL_DIR = (
    PROJECT_ROOT
    / "ml"
    / "models"
)


# ==========================================================
# HEADER
# ==========================================================

print()
print("=" * 70)
print("SECUREGUARD AI - BACKEND SHAP TEST")
print("=" * 70)

print()
print("Project root:")
print(PROJECT_ROOT)

print()
print("Model directory:")
print(MODEL_DIR)


# ==========================================================
# STEP 1 - SHAP
# ==========================================================

print()
print("=" * 70)
print("STEP 1 - SHAP")
print("=" * 70)

try:

    print(
        "SHAP version:",
        shap.__version__
    )

except Exception as exc:

    print(
        "SHAP import failed:"
    )

    print(exc)

    sys.exit(1)


# ==========================================================
# STEP 2 - LOAD PIPELINE
# ==========================================================

print()
print("=" * 70)
print("STEP 2 - LOAD RANDOM FOREST PIPELINE")
print("=" * 70)


model_path = (
    MODEL_DIR
    / "random_forest_fraud.pkl"
)


if not model_path.is_file():

    print(
        "Model not found:"
    )

    print(
        model_path
    )

    sys.exit(1)


try:

    pipeline = joblib.load(
        model_path
    )

except Exception as exc:

    print(
        "Could not load pipeline:"
    )

    print(exc)

    sys.exit(1)


print()
print(
    "Pipeline type:"
)

print(
    type(pipeline)
)


# ==========================================================
# STEP 3 - INSPECT PIPELINE
# ==========================================================

print()
print("=" * 70)
print("STEP 3 - INSPECT PIPELINE")
print("=" * 70)


print()

print(
    "Pipeline steps:"
)

print(
    pipeline.named_steps
)


print()

print(
    "Step names:"
)

print(
    list(
        pipeline.named_steps.keys()
    )
)


# ==========================================================
# STEP 4 - FIND PREPROCESSOR
# ==========================================================

print()
print("=" * 70)
print("STEP 4 - FIND PIPELINE PREPROCESSOR")
print("=" * 70)


preprocessor = None

model = None


for name, step in pipeline.named_steps.items():

    print(
        f"{name}: {type(step)}"
    )


    if hasattr(
        step,
        "transform"
    ) and hasattr(
        step,
        "transformers_"
    ):

        preprocessor = step


    if hasattr(
        step,
        "predict_proba"
    ):

        model = step


if preprocessor is None:

    print()
    print(
        "Could not identify ColumnTransformer "
        "inside the pipeline."
    )

    sys.exit(1)


if model is None:

    print()
    print(
        "Could not identify classifier "
        "inside the pipeline."
    )

    sys.exit(1)


print()

print(
    "Preprocessor:"
)

print(
    type(preprocessor)
)


print()

print(
    "Classifier:"
)

print(
    type(model)
)


# ==========================================================
# STEP 5 - RAW TEST TRANSACTION
# ==========================================================

print()
print("=" * 70)
print("STEP 5 - CREATE RAW TRANSACTION")
print("=" * 70)


transaction = pd.DataFrame([

    {

        "cc_num":
            "4532015112830366",

        "merchant":
            "Test Merchant",

        "category":
            "shopping",

        "amount":
            12500.00,

        "city":
            "Hyderabad",

        "state":
            "Telangana",

        "zip":
            "500001",

        "lat":
            17.3850,

        "long":
            78.4867,

        "device_type":
            "Web",

        "transaction_source":
            "Online",

        "gender":
            "M",

        "job":
            "Software Engineer",

    }

])


print()

print(
    transaction.to_string(
        index=False
    )
)


# ==========================================================
# IMPORTANT
# ==========================================================
#
# Your error says:
#
# ColumnTransformer expects 13 features.
#
# Therefore DO NOT manually pass:
#
# country
# city_pop
# customer_age
#
# unless the actual trained pipeline contains them.
#
# We use exactly the columns expected by
# the trained pipeline.
# ==========================================================


# ==========================================================
# STEP 6 - GET EXPECTED FEATURES
# ==========================================================

print()
print("=" * 70)
print("STEP 6 - PIPELINE EXPECTED FEATURES")
print("=" * 70)


try:

    expected_features = (
        list(
            preprocessor.feature_names_in_
        )
    )

except Exception:

    expected_features = list(
        transaction.columns
    )


print()

print(
    "Expected feature count:"
)

print(
    len(
        expected_features
    )
)


print()

print(
    "Expected features:"
)

for feature in expected_features:

    print(
        f" - {feature}"
    )


# ==========================================================
# STEP 7 - ALIGN TRANSACTION
# ==========================================================

print()
print("=" * 70)
print("STEP 7 - ALIGN RAW TRANSACTION")
print("=" * 70)


for feature in expected_features:

    if feature not in transaction.columns:

        transaction[feature] = 0


transaction = transaction[
    expected_features
]


print()

print(
    "Final raw input shape:"
)

print(
    transaction.shape
)


print()

print(
    "Final raw columns:"
)

print(
    list(
        transaction.columns
    )
)


# ==========================================================
# STEP 8 - PIPELINE PREDICTION
# ==========================================================

print()
print("=" * 70)
print("STEP 8 - PIPELINE PREDICTION")
print("=" * 70)


try:

    probabilities = (
        pipeline.predict_proba(
            transaction
        )
    )

except Exception as exc:

    print()
    print(
        "PIPELINE PREDICTION FAILED"
    )

    print()

    print(
        repr(exc)
    )

    sys.exit(1)


print()

print(
    "Prediction probabilities:"
)

print(
    probabilities
)


fraud_probability = float(
    probabilities[0][1]
)


print()

print(
    "Fraud probability:"
)

print(
    f"{fraud_probability:.6f}"
)

print(
    f"{fraud_probability * 100:.2f}%"
)


# ==========================================================
# STEP 9 - PIPELINE TRANSFORM
# ==========================================================

print()
print("=" * 70)
print("STEP 9 - TRANSFORM RAW FEATURES")
print("=" * 70)


try:

    transformed = (
        preprocessor.transform(
            transaction
        )
    )

except Exception as exc:

    print(
        "Preprocessor transformation failed:"
    )

    print(
        repr(exc)
    )

    sys.exit(1)


if hasattr(
    transformed,
    "toarray"
):

    transformed = (
        transformed.toarray()
    )


X = np.asarray(
    transformed,
    dtype=float
)


if X.ndim == 1:

    X = X.reshape(
        1,
        -1
    )


print()

print(
    "Transformed shape:"
)

print(
    X.shape
)


print()

print(
    "Transformed feature count:"
)

print(
    X.shape[1]
)


# ==========================================================
# STEP 10 - RANDOM FOREST DIRECT PREDICTION
# ==========================================================

print()
print("=" * 70)
print("STEP 10 - RANDOM FOREST DIRECT PREDICTION")
print("=" * 70)


try:

    rf_probabilities = (
        model.predict_proba(
            X
        )
    )

except Exception as exc:

    print(
        "Random Forest prediction failed:"
    )

    print(
        repr(exc)
    )

    sys.exit(1)


print()

print(
    "Random Forest probability:"
)

print(
    rf_probabilities
)


rf_fraud_probability = float(
    rf_probabilities[0][1]
)


print()

print(
    f"{rf_fraud_probability * 100:.2f}%"
)


# ==========================================================
# STEP 11 - CREATE SHAP EXPLAINER
# ==========================================================

print()
print("=" * 70)
print("STEP 11 - CREATE SHAP EXPLAINER")
print("=" * 70)


try:

    explainer = shap.TreeExplainer(
        model
    )

except Exception as exc:

    print(
        "TreeExplainer creation failed:"
    )

    print(
        repr(exc)
    )

    sys.exit(1)


print()

print(
    "TreeExplainer created successfully."
)


# ==========================================================
# STEP 12 - SHAP VALUES
# ==========================================================

print()
print("=" * 70)
print("STEP 12 - CALCULATE SHAP VALUES")
print("=" * 70)


try:

    shap_values = (
        explainer.shap_values(
            X
        )
    )

except Exception as exc:

    print(
        "SHAP calculation failed:"
    )

    print(
        repr(exc)
    )

    sys.exit(1)


print()

print(
    "Raw SHAP type:"
)

print(
    type(shap_values)
)


# ==========================================================
# STEP 13 - NORMALIZE SHAP
# ==========================================================

if isinstance(
    shap_values,
    list
):

    print()

    print(
        "SHAP returned list format."
    )

    print(
        "Number of classes:",
        len(shap_values)
    )


    if len(shap_values) > 1:

        values = (
            shap_values[1]
        )

    else:

        values = (
            shap_values[0]
        )

else:

    values = shap_values


values = np.asarray(
    values,
    dtype=float
)


print()

print(
    "SHAP shape before normalization:"
)

print(
    values.shape
)


# ==========================================================
# SHAP 3D FORMAT
# ==========================================================

if values.ndim == 3:

    print(
        "3D SHAP output detected."
    )


    if values.shape[0] == 1:

        values = values[0]


    if values.ndim == 2:

        if values.shape[1] == X.shape[1]:

            values = values[0]

        elif values.shape[0] == X.shape[1]:

            values = values[:, 0]


# ==========================================================
# SHAP 2D FORMAT
# ==========================================================

if values.ndim == 2:

    if values.shape[0] == 1:

        values = values[0]

    elif values.shape[1] == X.shape[1]:

        values = values[0]

    elif values.shape[0] == X.shape[1]:

        values = values[:, 0]


# ==========================================================
# VALIDATE SHAP
# ==========================================================

print()

print(
    "Final SHAP shape:"
)

print(
    values.shape
)


if values.ndim != 1:

    print()

    print(
        "ERROR: SHAP output is not a single feature vector."
    )

    sys.exit(1)


if len(values) != X.shape[1]:

    print()

    print(
        "ERROR: SHAP feature count mismatch."
    )

    print(
        "SHAP:",
        len(values)
    )

    print(
        "Model:",
        X.shape[1]
    )

    sys.exit(1)


print()

print(
    "SHAP feature count matches transformed model input."
)


# ==========================================================
# STEP 14 - FEATURE NAMES
# ==========================================================

print()
print("=" * 70)
print("STEP 14 - GET TRANSFORMED FEATURE NAMES")
print("=" * 70)


try:

    feature_names = list(
        preprocessor.get_feature_names_out()
    )

except Exception as exc:

    print(
        "Could not get feature names:"
    )

    print(
        repr(exc)
    )

    feature_names = [

        f"feature_{i + 1}"

        for i in range(
            len(values)
        )

    ]


if len(feature_names) != len(values):

    print()

    print(
        "Feature name count mismatch."
    )

    print(
        "Feature names:",
        len(feature_names)
    )

    print(
        "SHAP values:",
        len(values)
    )

    feature_names = [

        f"feature_{i + 1}"

        for i in range(
            len(values)
        )

    ]


print()

print(
    "Feature count:"
)

print(
    len(feature_names)
)


# ==========================================================
# STEP 15 - SHAP TABLE
# ==========================================================

print()
print("=" * 70)
print("STEP 15 - SHAP IMPORTANCE")
print("=" * 70)


shap_table = pd.DataFrame({

    "feature":
        feature_names,

    "shap_value":
        values,

    "absolute_impact":
        np.abs(values),

})


shap_table = (
    shap_table
    .sort_values(
        "absolute_impact",
        ascending=False
    )
    .reset_index(
        drop=True
    )
)


print()

print(
    shap_table.head(
        15
    ).to_string(
        index=False
    )
)


# ==========================================================
# STEP 16 - FRAUD DIRECTION
# ==========================================================

print()
print("=" * 70)
print("STEP 16 - FRAUD DRIVERS")
print("=" * 70)


for _, row in shap_table.head(
    10
).iterrows():

    feature = row[
        "feature"
    ]

    impact = float(
        row[
            "shap_value"
        ]
    )


    if impact > 0:

        direction = (
            "INCREASES FRAUD"
        )

    elif impact < 0:

        direction = (
            "DECREASES FRAUD"
        )

    else:

        direction = (
            "NEUTRAL"
        )


    print(
        f"{feature:<50} "
        f"{impact:>12.6f} "
        f"{direction}"
    )


# ==========================================================
# STEP 17 - BASE VALUE
# ==========================================================

print()
print("=" * 70)
print("STEP 17 - SHAP BASE VALUE")
print("=" * 70)


expected_value = (
    explainer.expected_value
)


if isinstance(
    expected_value,
    np.ndarray
):

    expected_value = (
        expected_value.tolist()
    )


if isinstance(
    expected_value,
    list
):

    if len(
        expected_value
    ) > 1:

        expected_value = (
            expected_value[1]
        )

    elif len(
        expected_value
    ) == 1:

        expected_value = (
            expected_value[0]
        )


print()

print(
    "Expected value:"
)

print(
    expected_value
)


# ==========================================================
# STEP 18 - SAVE RESULT
# ==========================================================

print()
print("=" * 70)
print("STEP 18 - SAVE SHAP RESULT")
print("=" * 70)


output_path = (
    PROJECT_ROOT
    / "shap_test_result.csv"
)


try:

    shap_table.to_csv(
        output_path,
        index=False
    )

    print()

    print(
        "Saved:"
    )

    print(
        output_path
    )

except Exception as exc:

    print(
        "Could not save result:"
    )

    print(
        repr(exc)
    )


# ==========================================================
# SUCCESS
# ==========================================================

print()
print("=" * 70)
print("SHAP TEST PASSED")
print("=" * 70)

print()

print(
    "Pipeline prediction: OK"
)

print(
    "Preprocessing: OK"
)

print(
    "Random Forest: OK"
)

print(
    "SHAP TreeExplainer: OK"
)

print(
    "SHAP values: OK"
)

print(
    "Feature matching: OK"
)

print()

print(
    f"Fraud probability: "
    f"{fraud_probability * 100:.2f}%"
)

print()

print(
    "SHAP backend test completed successfully."
)

print("=" * 70)