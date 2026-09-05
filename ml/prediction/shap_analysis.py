from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import shap


# ==========================================================
# SECUREGUARD AI
# SHAP ANALYSIS
# ==========================================================
#
# IMPORTANT:
#
# random_forest_fraud.pkl is assumed to be a model/pipeline
# that accepts RAW transaction features.
#
# SHAP works on the FINAL TREE MODEL.
#
# If the loaded object is:
#
#     Pipeline(
#         preprocessor,
#         RandomForestClassifier
#     )
#
# this module automatically:
#
#     1. extracts the preprocessor
#     2. transforms the raw transaction
#     3. extracts the Random Forest
#     4. runs TreeExplainer
#     5. maps transformed features back to original fields
#
# If the loaded object is already a RandomForestClassifier,
# the raw numeric input is used directly.
#
# ==========================================================


# ==========================================================
# ORIGINAL RANDOM FOREST FEATURES
# ==========================================================

RANDOM_FOREST_FEATURES = [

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
    +
    NUMERICAL_FEATURES
)


# ==========================================================
# SAFE FLOAT
# ==========================================================

def _safe_float(
    value: Any,
    default: float = 0.0,
) -> float:

    try:

        result = float(value)

        if not np.isfinite(result):

            return default

        return result

    except (
        TypeError,
        ValueError,
    ):

        return default


# ==========================================================
# DENSE ARRAY
# ==========================================================

def _to_dense(
    value: Any,
) -> np.ndarray:

    if hasattr(
        value,
        "toarray",
    ):

        value = value.toarray()

    elif hasattr(
        value,
        "todense",
    ):

        value = np.asarray(
            value.todense()
        )

    array = np.asarray(
        value,
        dtype=np.float64,
    )

    if array.ndim == 0:

        array = array.reshape(
            1,
            1,
        )

    elif array.ndim == 1:

        array = array.reshape(
            1,
            -1,
        )

    return array


# ==========================================================
# EXPECTED VALUE
# ==========================================================

def _get_expected_value(
    explainer: Any,
) -> float:

    value = getattr(
        explainer,
        "expected_value",
        0.0,
    )

    if isinstance(
        value,
        np.ndarray,
    ):

        value = value.tolist()

    if isinstance(
        value,
        (list, tuple),
    ):

        if len(value) > 1:

            value = value[1]

        elif len(value) == 1:

            value = value[0]

        else:

            value = 0.0

    return _safe_float(
        value,
        0.0,
    )


# ==========================================================
# NORMALIZE SHAP OUTPUT
# ==========================================================

def _normalize_shap_values(
    shap_result: Any,
    feature_count: int,
) -> np.ndarray:

    # ------------------------------------------------------
    # SHAP Explanation
    # ------------------------------------------------------

    if isinstance(
        shap_result,
        shap.Explanation,
    ):

        values = (
            shap_result.values
        )

    else:

        values = shap_result


    # ------------------------------------------------------
    # LIST OUTPUT
    # ------------------------------------------------------

    if isinstance(
        values,
        list,
    ):

        if len(values) == 0:

            raise ValueError(
                "SHAP returned an empty list."
            )

        # Binary classification
        #
        # index 0 = legitimate
        # index 1 = fraud

        if len(values) > 1:

            values = values[1]

        else:

            values = values[0]


    values = np.asarray(
        values,
        dtype=np.float64,
    )


    # ------------------------------------------------------
    # ONE DIMENSION
    # ------------------------------------------------------

    if values.ndim == 1:

        values = values.reshape(
            1,
            -1,
        )


    # ------------------------------------------------------
    # THREE DIMENSIONS
    # ------------------------------------------------------

    elif values.ndim == 3:

        # samples x features x classes

        if (
            values.shape[1] == feature_count
            and
            values.shape[2] >= 2
        ):

            values = values[
                :,
                :,
                1,
            ]

        # samples x classes x features

        elif (
            values.shape[1] >= 2
            and
            values.shape[2] == feature_count
        ):

            values = values[
                :,
                1,
                :
            ]

        else:

            raise ValueError(
                "Unsupported SHAP output shape: "
                f"{values.shape}"
            )


    elif values.ndim != 2:

        raise ValueError(
            "Unsupported SHAP output dimensions: "
            f"{values.ndim}"
        )


    # ------------------------------------------------------
    # FINAL VALIDATION
    # ------------------------------------------------------

    if values.ndim != 2:

        raise ValueError(
            "SHAP values must be a 2D matrix."
        )


    if values.shape[1] != feature_count:

        raise ValueError(
            "SHAP feature count mismatch. "
            f"SHAP returned {values.shape[1]} "
            f"features but model input contains "
            f"{feature_count} features."
        )


    return values


# ==========================================================
# FIND FINAL TREE MODEL
# ==========================================================

def _extract_tree_model(
    model: Any,
) -> tuple[Any, Any]:
    """
    Returns:

        tree_model
        preprocessor

    Supports:

        RandomForestClassifier

    and:

        sklearn Pipeline
            |
            +-- preprocessing
            |
            +-- RandomForestClassifier
    """

    # ------------------------------------------------------
    # Pipeline
    # ------------------------------------------------------

    if hasattr(
        model,
        "steps",
    ):

        steps = model.steps

        if not steps:

            raise ValueError(
                "The Random Forest pipeline contains no steps."
            )

        tree_model = steps[-1][1]

        preprocessor = None

        if len(steps) > 1:

            transformers = []

            for name, transformer in steps[:-1]:

                transformers.append(
                    (
                        name,
                        transformer,
                    )
                )

            if len(transformers) == 1:

                preprocessor = (
                    transformers[0][1]
                )

            else:

                # Reconstruct pipeline preprocessing
                from sklearn.pipeline import Pipeline

                preprocessor = Pipeline(
                    transformers
                )

        return (
            tree_model,
            preprocessor,
        )


    # ------------------------------------------------------
    # Direct Random Forest
    # ------------------------------------------------------

    return (
        model,
        None,
    )


# ==========================================================
# GET FEATURE NAMES
# ==========================================================

def _get_feature_names(
    preprocessor: Any,
    feature_count: int,
) -> list[str]:

    # ------------------------------------------------------
    # Preprocessor names
    # ------------------------------------------------------

    if preprocessor is not None:

        try:

            names = list(
                preprocessor.get_feature_names_out(
                    RANDOM_FOREST_FEATURES
                )
            )

            if len(names) == feature_count:

                return [
                    str(name)
                    for name in names
                ]

        except Exception:

            pass


        try:

            names = list(
                preprocessor.get_feature_names_out()
            )

            if len(names) == feature_count:

                return [
                    str(name)
                    for name in names
                ]

        except Exception:

            pass


    # ------------------------------------------------------
    # Direct model fallback
    # ------------------------------------------------------

    if len(
        RANDOM_FOREST_FEATURES
    ) == feature_count:

        return list(
            RANDOM_FOREST_FEATURES
        )


    # ------------------------------------------------------
    # Generic fallback
    # ------------------------------------------------------

    return [

        f"feature_{index}"

        for index in range(
            feature_count
        )

    ]


# ==========================================================
# CLEAN FEATURE NAME
# ==========================================================

def _clean_feature_name(
    name: str,
) -> str:

    name = str(name)

    if "__" in name:

        name = name.split(
            "__",
            1,
        )[1]

    return name


# ==========================================================
# MAP TRANSFORMED FEATURE
# ==========================================================

def _get_source_feature(
    transformed_name: str,
) -> str:

    name = _clean_feature_name(
        transformed_name
    )


    # ------------------------------------------------------
    # Exact match
    # ------------------------------------------------------

    if name in FEATURES:

        return name


    # ------------------------------------------------------
    # One-hot encoded feature
    # ------------------------------------------------------

    matches = []

    for feature in FEATURES:

        if name.startswith(
            feature + "_"
        ):

            matches.append(
                feature
            )


    if matches:

        return max(
            matches,
            key=len,
        )


    # ------------------------------------------------------
    # General fallback
    # ------------------------------------------------------

    for feature in FEATURES:

        if feature in name:

            return feature


    return name


# ==========================================================
# DISPLAY VALUE
# ==========================================================

def _get_display_value(
    transaction: pd.DataFrame,
    feature: str,
) -> str:

    if feature not in transaction.columns:

        return "N/A"


    value = (
        transaction.iloc[0][feature]
    )


    if pd.isna(value):

        return "Missing"


    if feature == "amount":

        return (
            f"{_safe_float(value):.2f}"
        )


    if feature in {
        "zip",
        "city_pop",
        "customer_age",
    }:

        try:

            return str(
                int(
                    float(value)
                )
            )

        except (
            TypeError,
            ValueError,
        ):

            return str(value)


    if feature in {
        "lat",
        "long",
    }:

        try:

            return (
                f"{float(value):.6f}"
            )

        except (
            TypeError,
            ValueError,
        ):

            return str(value)


    if feature == "cc_num":

        value_string = str(
            value
        )

        if len(value_string) > 8:

            return (
                value_string[:4]
                +
                "••••"
                +
                value_string[-4:]
            )


    return str(value)


# ==========================================================
# BUILD FACTOR
# ==========================================================

def _build_factor(
    feature: str,
    value: str,
    impact: float,
) -> dict[str, Any]:

    if impact > 0:

        direction = (
            "increases_fraud_probability"
        )

    elif impact < 0:

        direction = (
            "decreases_fraud_probability"
        )

    else:

        direction = "neutral"


    return {

        "feature":
            feature,

        "value":
            value,

        "impact":
            round(
                impact,
                6,
            ),

        "absolute_impact":
            round(
                abs(impact),
                6,
            ),

        "direction":
            direction,

    }


# ==========================================================
# AGGREGATE SHAP
# ==========================================================

def _aggregate_shap_values(
    transaction: pd.DataFrame,
    feature_names: list[str],
    shap_values: np.ndarray,
) -> list[dict[str, Any]]:

    if shap_values.ndim != 2:

        raise ValueError(
            "SHAP values must be 2-dimensional."
        )


    if shap_values.shape[0] == 0:

        return []


    values = (
        shap_values[0]
    )


    aggregated: dict[
        str,
        float,
    ] = {}


    for index, transformed_name in enumerate(
        feature_names
    ):

        if index >= len(values):

            break


        source_feature = (
            _get_source_feature(
                transformed_name
            )
        )


        impact = _safe_float(
            values[index],
            0.0,
        )


        if source_feature not in aggregated:

            aggregated[
                source_feature
            ] = 0.0


        aggregated[
            source_feature
        ] += impact


    factors = []


    for feature, impact in (
        aggregated.items()
    ):

        factors.append(
            _build_factor(

                feature=feature,

                value=_get_display_value(
                    transaction,
                    feature,
                ),

                impact=impact,

            )
        )


    factors.sort(
        key=lambda item:
            item["absolute_impact"],
        reverse=True,
    )


    return factors


# ==========================================================
# CREATE SUMMARY
# ==========================================================

def _create_summary(
    factors: list[dict[str, Any]],
) -> str:

    if not factors:

        return ""


    return ", ".join(

        (
            f"{factor['feature']}="
            f"{factor['impact']:.4f}"
        )

        for factor in factors[:10]

    )


# ==========================================================
# EXPLAIN PREDICTION
# ==========================================================

def explain_prediction(
    transaction: pd.DataFrame,
    model: Any,
) -> dict[str, Any]:

    # ======================================================
    # VALIDATION
    # ======================================================

    if not isinstance(
        transaction,
        pd.DataFrame,
    ):

        raise TypeError(
            "transaction must be a pandas DataFrame."
        )


    if transaction.empty:

        raise ValueError(
            "transaction cannot be empty."
        )


    # ======================================================
    # ENSURE REQUIRED FEATURES
    # ======================================================

    missing = [

        feature

        for feature in RANDOM_FOREST_FEATURES

        if feature not in transaction.columns

    ]


    if missing:

        raise ValueError(
            "Missing Random Forest features: "
            +
            ", ".join(missing)
        )


    raw_transaction = (
        transaction[
            RANDOM_FOREST_FEATURES
        ]
        .copy()
    )


    # ======================================================
    # EXTRACT MODEL
    # ======================================================

    tree_model, preprocessor = (
        _extract_tree_model(
            model
        )
    )


    # ======================================================
    # TRANSFORM INPUT
    # ======================================================

    if preprocessor is not None:

        processed_features = (
            preprocessor.transform(
                raw_transaction
            )
        )

    else:

        processed_features = (
            raw_transaction
        )


    numeric_features = _to_dense(
        processed_features
    )


    feature_count = (
        numeric_features.shape[1]
    )


    # ======================================================
    # CREATE SHAP EXPLAINER
    # ======================================================

    try:

        explainer = (
            shap.TreeExplainer(
                tree_model
            )
        )

    except Exception as exc:

        raise RuntimeError(
            "Unable to create SHAP "
            f"TreeExplainer: {exc}"
        ) from exc


    # ======================================================
    # CALCULATE SHAP
    # ======================================================

    try:

        shap_result = (
            explainer.shap_values(
                numeric_features
            )
        )

    except Exception as exc:

        raise RuntimeError(
            "Unable to calculate SHAP values: "
            f"{exc}"
        ) from exc


    # ======================================================
    # NORMALIZE SHAP
    # ======================================================

    shap_values = (
        _normalize_shap_values(
            shap_result,
            feature_count,
        )
    )


    # ======================================================
    # EXPECTED VALUE
    # ======================================================

    expected_value = (
        _get_expected_value(
            explainer
        )
    )


    # ======================================================
    # FEATURE NAMES
    # ======================================================

    feature_names = (
        _get_feature_names(
            preprocessor,
            feature_count,
        )
    )


    # ======================================================
    # AGGREGATE
    # ======================================================

    factors = (
        _aggregate_shap_values(

            transaction=raw_transaction,

            feature_names=feature_names,

            shap_values=shap_values,

        )
    )


    top_factors = factors[:10]


    # ======================================================
    # MODEL PROBABILITY
    # ======================================================

    prediction_probability = None


    if hasattr(
        model,
        "predict_proba",
    ):

        try:

            probability = (
                model.predict_proba(
                    raw_transaction
                )
            )


            if (
                probability.ndim >= 2
                and
                probability.shape[1] > 1
            ):

                prediction_probability = (
                    _safe_float(
                        probability[0][1],
                        0.0,
                    )
                )

        except Exception:

            prediction_probability = None


    # ======================================================
    # SHAP SUM
    # ======================================================

    shap_sum = _safe_float(
        np.sum(
            shap_values[0]
        ),
        0.0,
    )


    # ======================================================
    # FRONTEND FEATURES
    # ======================================================

    frontend_features = []


    for factor in top_factors:

        frontend_features.append({

            "feature":
                factor["feature"],

            "value":
                factor["value"],

            "impact":
                factor["impact"],

            "absolute_impact":
                factor["absolute_impact"],

            "direction":
                factor["direction"],

        })


    # ======================================================
    # RETURN
    # ======================================================

    return {

        "available":
            True,

        "method":
            "SHAP TreeExplainer",

        "model":
            "Random Forest",

        "explained_class":
            "fraud",

        "base_value":
            round(
                expected_value,
                6,
            ),

        "model_fraud_probability":

            (
                round(
                    prediction_probability,
                    6,
                )

                if prediction_probability
                is not None

                else None
            ),

        "shap_sum":
            round(
                shap_sum,
                6,
            ),

        "top_factors":
            top_factors,

        "features":
            frontend_features,

        "summary":
            _create_summary(
                top_factors
            ),

    }


# ==========================================================
# SAFE SHAP
# ==========================================================

def safe_explain_prediction(
    transaction: pd.DataFrame,
    model: Any,
) -> dict[str, Any]:

    try:

        return explain_prediction(
            transaction=transaction,
            model=model,
        )

    except Exception as exc:

        print(
            "=========================================="
        )

        print(
            "SHAP EXPLANATION FAILED"
        )

        print(
            f"{type(exc).__name__}: {exc}"
        )

        print(
            "=========================================="
        )


        return {

            "available":
                False,

            "method":
                "SHAP TreeExplainer",

            "model":
                "Random Forest",

            "explained_class":
                "fraud",

            "base_value":
                None,

            "model_fraud_probability":
                None,

            "shap_sum":
                None,

            "top_factors":
                [],

            "features":
                [],

            "summary":
                None,

            "error":
                str(exc),

        }


# ==========================================================
# PUBLIC API
# ==========================================================

__all__ = [

    "RANDOM_FOREST_FEATURES",

    "CATEGORICAL_FEATURES",

    "NUMERICAL_FEATURES",

    "FEATURES",

    "explain_prediction",

    "safe_explain_prediction",

]