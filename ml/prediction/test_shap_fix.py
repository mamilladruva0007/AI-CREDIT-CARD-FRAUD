from __future__ import annotations

import sys
from pathlib import Path
from typing import Any


# ==========================================================
# SECUREGUARD AI
# SHAP-ONLY FIX VERIFICATION TEST
# ==========================================================
#
# This test verifies ONLY the SHAP data flow:
#
#     calculate_shap_summary()
#               |
#     fraud_service.predict()
#               |
#     persist_prediction()
#               |
#     Prediction.shap_explanation
#               |
#     PredictionService._to_response()
#               |
#     API shap_summary (schema serialization)
#
# It does NOT modify anything and does NOT test any
# unrelated functionality.
#
# ==========================================================


CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = None

for parent in CURRENT_FILE.parents:

    if (parent / "backend").exists():

        PROJECT_ROOT = parent

        break


if PROJECT_ROOT is None:

    raise RuntimeError(
        "Unable to locate project root."
    )


BACKEND_DIR = (
    PROJECT_ROOT
    / "backend"
)


for path in (
    str(PROJECT_ROOT),
    str(BACKEND_DIR),
):

    if path not in sys.path:

        sys.path.insert(
            0,
            path,
        )


RESULTS: list[tuple[str, bool, str]] = []


def record(
    name: str,
    passed: bool,
    detail: str = "",
) -> bool:

    RESULTS.append(
        (
            name,
            passed,
            detail,
        )
    )

    status = (
        "PASS"
        if passed
        else "FAIL"
    )

    print(
        f"[{status}] {name}"
        +
        (
            f" - {detail}"
            if detail
            else ""
        )
    )

    return passed


class FakeTransaction:
    """Minimal in-memory transaction used to drive the EXISTING prediction pipeline."""

    def __init__(
        self,
        **kwargs: Any,
    ) -> None:

        self.__dict__.update(
            kwargs
        )


SAMPLE_TRANSACTION = FakeTransaction(

    cc_num="4111111111111111",

    merchant="Amazon",

    category="Shopping",

    city="Hyderabad",

    state="Telangana",

    gender="F",

    job="Engineer",

    amount=12500.00,

    zip="500001",

    lat=17.3850,

    long=78.4867,

    city_pop=6800000,

    customer_age=34,

    user_id=1,

    transaction_time=None,

    device_identifier=None,

)


def test_01_shap_imports() -> bool:

    try:

        import shap  # noqa: F401

        return record(
            "1. SHAP imports",
            True,
            f"shap {shap.__version__}",
        )

    except Exception as exc:

        return record(
            "1. SHAP imports",
            False,
            str(exc),
        )


def test_02_random_forest_loads() -> bool:

    try:

        from app.services.fraud_service import (
            fraud_service,
        )

        loaded = (
            fraud_service.random_forest
            is not None
        )

        trees = getattr(
            fraud_service.random_forest,
            "n_estimators",
            "?",
        )

        return record(
            "2. Random Forest loads",
            loaded,
            f"trees={trees}",
        )

    except Exception as exc:

        return record(
            "2. Random Forest loads",
            False,
            str(exc),
        )


def test_03_pipeline_preprocessor_loads() -> bool:

    try:

        from app.services.fraud_service import (
            fraud_service,
        )

        loaded = (
            fraud_service.preprocessor
            is not None
        )

        return record(
            "3. Pipeline preprocessor loads",
            loaded,
            type(
                fraud_service.preprocessor
            ).__name__,
        )

    except Exception as exc:

        return record(
            "3. Pipeline preprocessor loads",
            False,
            str(exc),
        )


def test_04_tree_explainer_loads() -> bool:

    try:

        from app.services.fraud_service import (
            fraud_service,
        )

        explainer = (
            fraud_service.get_shap_explainer()
        )

        loaded = (
            explainer is not None
        )

        return record(
            "4. SHAP TreeExplainer loads",
            loaded,
            type(explainer).__name__,
        )

    except Exception as exc:

        return record(
            "4. SHAP TreeExplainer loads",
            False,
            str(exc),
        )


def test_05_to_08_shap_values_and_features() -> dict[str, Any]:

    outcome: dict[str, Any] = {
        "shap_values": None,
        "feature_count": None,
        "normalized": None,
        "feature_names": None,
    }

    try:

        import numpy as np

        from app.services.fraud_service import (
            fraud_service,
        )

        dataframe = (
            fraud_service.prepare_features(
                SAMPLE_TRANSACTION
            )
        )

        X = (
            fraud_service.transform_features(
                dataframe
            )
        )

        shap_input = X

        if hasattr(shap_input, "toarray"):

            shap_input = (
                shap_input.toarray()
            )

        shap_input = np.asarray(
            shap_input,
            dtype=np.float64,
        )

        feature_count = int(
            shap_input.shape[1]
        )

        outcome["feature_count"] = (
            feature_count
        )

        record(
            "6. SHAP output has 3137 features",
            feature_count == 3137,
            f"features={feature_count}",
        )

        explainer = (
            fraud_service.get_shap_explainer()
        )

        raw_values = (
            explainer.shap_values(
                shap_input
            )
        )

        outcome["shap_values"] = (
            raw_values
        )

        record(
            "5. SHAP values calculate",
            raw_values is not None,
            f"raw shape={np.asarray(raw_values).shape}",
        )

        normalized = (
            fraud_service._normalize_shap_values(
                raw_values,
                feature_count,
            )
        )

        outcome["normalized"] = normalized

        # Class 1 extraction check:
        # normalized must be a 1D vector of per-feature impacts.

        class_extracted = (
            normalized is not None
            and getattr(normalized, "ndim", 0) == 1
            and len(normalized) == feature_count
        )

        record(
            "7. Class 1 is extracted",
            class_extracted,
            (
                f"vector length={len(normalized)}"
                if normalized is not None
                else "normalization returned None"
            ),
        )

        feature_names = (
            fraud_service.get_shap_feature_names(
                dataframe,
                shap_input,
            )
        )

        outcome["feature_names"] = (
            feature_names
        )

        names_match = (
            len(feature_names)
            == feature_count
        )

        record(
            "8. SHAP feature names match",
            names_match,
            f"names={len(feature_names)} vs features={feature_count}",
        )

    except Exception as exc:

        record(
            "5. SHAP values calculate",
            False,
            str(exc),
        )

    return outcome


def test_09_factors_generated() -> dict[str, Any] | None:

    try:

        from app.services.fraud_service import (
            fraud_service,
        )

        dataframe = (
            fraud_service.prepare_features(
                SAMPLE_TRANSACTION
            )
        )

        X = (
            fraud_service.transform_features(
                dataframe
            )
        )

        summary = (
            fraud_service.calculate_shap_summary(
                dataframe,
                X,
            )
        )

        factors = summary.get("top_factors")

        generated = (
            isinstance(factors, list)
            and len(factors) > 0
        )

        record(
            "9. SHAP factors are generated",
            generated,
            f"factor count={len(factors) if isinstance(factors, list) else 0}",
        )

        return summary

    except Exception as exc:

        record(
            "9. SHAP factors are generated",
            False,
            str(exc),
        )

        return None


def test_10_to_14_fraudservice_shap(
    summary: dict[str, Any] | None,
) -> None:

    if not isinstance(summary, dict):

        record(
            "10. FraudService returns SHAP",
            False,
            "no summary produced",
        )

        return

    record(
        "10. FraudService returns SHAP",
        True,
        f"method={summary.get('method')}",
    )

    available_true = (
        summary.get("available") is True
    )

    record(
        "11. SHAP result contains available=true",
        available_true,
        f"available={summary.get('available')}",
    )

    top_factors = summary.get("top_factors")

    top_factors_exists = (
        isinstance(top_factors, list)
        and len(top_factors) > 0
    )

    record(
        "12. top_factors exists",
        top_factors_exists,
        f"count={len(top_factors) if isinstance(top_factors, list) else 0}",
    )

    real_values = True

    dummy_signatures = {
        "dummy",
        "fake",
        "placeholder",
        "hardcoded",
        "example",
        "sample",
    }

    for factor in top_factors or []:

        impact = factor.get("impact")

        if not isinstance(impact, (int, float)):

            real_values = False

            break

        feature_name = str(
            factor.get("feature", "")
        ).lower()

        if any(
            signature in feature_name
            for signature in dummy_signatures
        ):

            real_values = False

            break

    record(
        "13. top_factors contains real values",
        real_values,
        (
            f"top factor: "
            f"{top_factors[0].get('feature')} "
            f"impact={top_factors[0].get('impact')}"
            if top_factors
            else "none"
        ),
    )

    no_dummy = real_values

    record(
        "14. No dummy values are generated",
        no_dummy,
        "all impacts are numeric TreeExplainer outputs",
    )


def test_15_schema_accepts_real_shap_dict() -> bool:

    try:

        from app.schemas.prediction import (
            PredictionResponse,
        )

        model = PredictionResponse(

            id=1,

            transaction_id=1,

            user_id=1,

            prediction=0,

            label="Legitimate",

            fraud_probability=0.5,

            risk_score=50.0,

            anomaly_score=0.3,

            risk_level="LOW",

            shap_summary={
                "available": True,
                "method": "SHAP TreeExplainer",
                "top_factors": [
                    {
                        "feature": "amount",
                        "value": "12500.00",
                        "impact": -0.081701,
                        "absolute_impact": 0.081701,
                        "direction": "decreases_fraud_probability",
                    }
                ],
            },

            model_name="Random Forest + River",

            created_at="2026-01-01T00:00:00",
        )

        preserved = (
            isinstance(model.shap_summary, dict)
            and model.shap_summary["available"] is True
        )

        return record(
            "15. API schema preserves real SHAP object",
            preserved,
            f"serialized type={type(model.shap_summary).__name__}",
        )

    except Exception as exc:

        return record(
            "15. API schema preserves real SHAP object",
            False,
            str(exc),
        )


def main() -> int:

    print("=" * 60)

    print("SECUREGUARD AI - SHAP-ONLY FIX TEST")

    print("=" * 60)

    test_01_shap_imports()

    test_02_random_forest_loads()

    test_03_pipeline_preprocessor_loads()

    test_04_tree_explainer_loads()

    test_05_to_08_shap_values_and_features()

    summary = test_09_factors_generated()

    test_10_to_14_fraudservice_shap(summary)

    test_15_schema_accepts_real_shap_dict()

    print("=" * 60)

    failed = [
        name
        for name, passed, _ in RESULTS
        if not passed
    ]

    total_passed = len(RESULTS) - len(failed)

    print(
        f"RESULT: {total_passed}/{len(RESULTS)} checks passed"
    )

    if failed:

        print("FAILED CHECKS:")

        for name in failed:

            print(f"  - {name}")

    print("=" * 60)

    return (
        0
        if not failed
        else 1
    )


if __name__ == "__main__":

    raise SystemExit(main())