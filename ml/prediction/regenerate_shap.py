from __future__ import annotations

import sys
from pathlib import Path


# ==========================================================
# SECUREGUARD AI
# SHAP-ONLY HISTORICAL REGENERATION
# ==========================================================
#
# PURPOSE:
#
#     Historical Prediction rows were created before SHAP
#     persistence existed, so their shap_explanation is NULL.
#
#     This script regenerates ONLY the shap_explanation field
#     by passing each stored transaction through the EXISTING
#     FraudService.calculate_shap_summary() (shap.TreeExplainer).
#
# STRICT SCOPE:
#
#     - Updates ONLY Prediction.shap_explanation
#     - Does NOT touch prediction / fraud_probability /
#       anomaly_score / risk_score / risk_level
#     - Does NOT fabricate or hardcode any SHAP values
#     - Uses only real values returned by shap.TreeExplainer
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


if str(BACKEND_DIR) not in sys.path:

    sys.path.insert(
        0,
        str(BACKEND_DIR),
    )


from app.database.connection import SessionLocal  # noqa: E402

from app.models.prediction import Prediction  # noqa: E402

from app.models.transaction import Transaction  # noqa: E402

from app.services.fraud_service import (  # noqa: E402
    fraud_service,
)


def regenerate_missing_shap() -> int:

    db = SessionLocal()

    regenerated = 0

    skipped = 0

    failed = 0

    try:

        predictions = (
            db.query(Prediction)
            .filter(
                Prediction.shap_explanation.is_(None)
            )
            .all()
        )

        print("=" * 60)

        print(
            "SHAP-ONLY REGENERATION FOR HISTORICAL RECORDS"
        )

        print(
            f"Predictions with NULL shap_explanation: "
            f"{len(predictions)}"
        )

        print("=" * 60)

        for prediction in predictions:

            transaction = (
                db.query(Transaction)
                .filter(
                    Transaction.transaction_id
                    == prediction.transaction_id
                )
                .first()
            )

            if transaction is None:

                skipped += 1

                print(
                    f"[SKIP] prediction_id="
                    f"{prediction.prediction_id} "
                    f"transaction not found."
                )

                continue

            try:

                dataframe = (
                    fraud_service.prepare_features(
                        transaction
                    )
                )

                X = (
                    fraud_service.transform_features(
                        dataframe
                    )
                )

                shap_summary = (
                    fraud_service.calculate_shap_summary(
                        dataframe,
                        X,
                    )
                )

                if (
                    isinstance(shap_summary, dict)
                    and
                    shap_summary.get("available") is True
                ):

                    # ------------------------------------------
                    # UPDATE ONLY THE SHAP FIELD
                    # ------------------------------------------

                    prediction.shap_explanation = (
                        shap_summary
                    )

                    db.commit()

                    regenerated += 1

                    top_factor = (
                        shap_summary[
                            "top_factors"
                        ][0]
                        if shap_summary.get(
                            "top_factors"
                        )
                        else {}
                    )

                    print(
                        f"[OK] prediction_id="
                        f"{prediction.prediction_id} "
                        f"top factor: "
                        f"{top_factor.get('feature')} "
                        f"impact={top_factor.get('impact')}"
                    )

                else:

                    failed += 1

                    print(
                        f"[FAIL] prediction_id="
                        f"{prediction.prediction_id} "
                        f"SHAP unavailable: "
                        f"{shap_summary.get('error')}"
                    )

            except Exception as exc:

                db.rollback()

                failed += 1

                print(
                    f"[ERROR] prediction_id="
                    f"{prediction.prediction_id}: "
                    f"{type(exc).__name__}: {exc}"
                )

        print("=" * 60)

        print(
            f"Regenerated: {regenerated}, "
            f"Skipped: {skipped}, "
            f"Failed: {failed}"
        )

        print("=" * 60)

        return regenerated

    finally:

        db.close()


if __name__ == "__main__":

    regenerate_missing_shap()