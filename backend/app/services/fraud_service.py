from __future__ import annotations

from pathlib import Path
from typing import Any
import sys
import time

import joblib
import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from app.models.fraud_alert import FraudAlert
from app.models.prediction import Prediction
from app.models.transaction import Transaction


# ==========================================================
# PROJECT ROOT
# ==========================================================

CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = None

for parent in CURRENT_FILE.parents:

    if (parent / "ml").exists():

        PROJECT_ROOT = parent
        break


if PROJECT_ROOT is None:

    PROJECT_ROOT = CURRENT_FILE.parents[2]


if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


# ==========================================================
# RIVER
# ==========================================================

from ml.prediction.anomaly_detection import (
    detect_anomaly,
)


# ==========================================================
# MODEL DIRECTORY
# ==========================================================

MODEL_DIR = (
    PROJECT_ROOT
    / "ml"
    / "models"
)


SHAP_EXPLAINER_PATH = (
    MODEL_DIR
    / "shap_explainer.pkl"
)


# ==========================================================
# ENSEMBLE MODEL WEIGHTS
# ==========================================================

# Random Forest = 40%
# River anomaly detection = 60%

RANDOM_FOREST_WEIGHT = 0.40

RIVER_ANOMALY_WEIGHT = 0.60


# ==========================================================
# RANDOM FOREST RAW FEATURES
# ==========================================================

RF_FEATURES = [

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


# ==========================================================
# FRAUD SERVICE
# ==========================================================

class FraudService:

    def __init__(self):

        self.random_forest = None

        self.preprocessor = None

        self.rf_features = list(
            RF_FEATURES
        )

        self.model_is_pipeline = False

        self.shap_explainer = None

        self.river_model_path = (
            MODEL_DIR
            / "river_anomaly.pkl"
        )

        self.river_available = False

        self._load_random_forest()

        self.river_available = (
            self.river_model_path.is_file()
            and
            self.river_model_path.stat().st_size > 0
        )

        self._initialize_shap()


    # ======================================================
    # LOAD RANDOM FOREST
    # ======================================================

    def _load_random_forest(self):

        candidates = [

            "random_forest_fraud.pkl",

            "random_forest.pkl",

        ]

        model_data = None

        loaded_filename = None

        last_error = None


        for filename in candidates:

            model_path = (
                MODEL_DIR
                / filename
            )


            if not model_path.is_file():

                continue


            if model_path.stat().st_size == 0:

                continue


            try:

                model_data = joblib.load(
                    model_path
                )

                loaded_filename = filename

                break


            except Exception as exc:

                last_error = exc


        if model_data is None:

            raise FileNotFoundError(

                "Unable to load Random Forest model. "
                f"Checked: {candidates}. "
                f"Last error: {last_error}"

            )


        print("=" * 60)

        print(
            "SECUREGUARD AI - RANDOM FOREST MODEL"
        )

        print(
            f"Model file: {loaded_filename}"
        )


        # ==================================================
        # DICTIONARY MODEL
        # ==================================================

        if isinstance(
            model_data,
            dict,
        ):

            self.random_forest = (
                model_data.get("model")
            )


            if self.random_forest is None:

                self.random_forest = (
                    model_data.get("classifier")
                )


            if self.random_forest is None:

                self.random_forest = (
                    model_data.get("estimator")
                )


            if self.random_forest is None:

                self.random_forest = model_data


            self.preprocessor = (
                model_data.get(
                    "preprocessor"
                )
            )


            saved_features = (
                model_data.get(
                    "features"
                )
            )


            if saved_features:

                self.rf_features = [

                    str(feature)

                    for feature in saved_features

                ]


        else:

            self.random_forest = model_data


        # ==================================================
        # PIPELINE DETECTION
        # ==================================================

        try:

            from sklearn.pipeline import Pipeline


            if isinstance(
                self.random_forest,
                Pipeline,
            ):

                self.model_is_pipeline = True

                steps = (
                    self.random_forest.steps
                )


                print(
                    "Pipeline detected."
                )


                print(
                    "Pipeline steps:",
                    [
                        name
                        for name, _ in steps
                    ],
                )


                if len(steps) < 2:

                    raise ValueError(
                        "Random Forest pipeline must contain "
                        "a preprocessor and classifier."
                    )


                # ------------------------------------------
                # FINAL CLASSIFIER
                # ------------------------------------------

                final_estimator = (
                    steps[-1][1]
                )


                # ------------------------------------------
                # PREPROCESSOR
                # ------------------------------------------

                pipeline_preprocessor = (
                    Pipeline(
                        steps[:-1]
                    )
                )


                self.preprocessor = (
                    pipeline_preprocessor
                )


                self.random_forest = (
                    final_estimator
                )


                print(
                    "Final classifier extracted:"
                )


                print(
                    type(
                        self.random_forest
                    )
                )


                print(
                    "Pipeline preprocessor extracted:"
                )


                print(
                    type(
                        self.preprocessor
                    )
                )


        except Exception as exc:

            print(
                "Pipeline detection warning:",
                repr(exc)
            )


        # ==================================================
        # SEPARATE PREPROCESSOR
        # ==================================================

        if self.preprocessor is None:

            preprocessor_path = (
                MODEL_DIR
                / "preprocessor.pkl"
            )


            if preprocessor_path.is_file():

                try:

                    self.preprocessor = (
                        joblib.load(
                            preprocessor_path
                        )
                    )


                    print(
                        "Separate preprocessor loaded."
                    )


                except Exception as exc:

                    print(
                        "Preprocessor loading failed:",
                        repr(exc)
                    )


        # ==================================================
        # VALIDATION
        # ==================================================

        if self.random_forest is None:

            raise ValueError(
                "Random Forest estimator is None."
            )


        if not hasattr(
            self.random_forest,
            "predict_proba",
        ):

            raise TypeError(
                "Loaded Random Forest does not "
                "provide predict_proba()."
            )


        print(
            "Random Forest:",
            type(
                self.random_forest
            )
        )


        print(
            "Preprocessor:",
            type(
                self.preprocessor
            )
            if self.preprocessor is not None
            else "None"
        )


        print(
            "Raw feature count:",
            len(
                self.rf_features
            )
        )


        print(
            "Raw features:",
            self.rf_features
        )


        print("=" * 60)


    # ======================================================
    # LOAD MODEL
    # ======================================================

    @staticmethod
    def load_model(
        filename: str,
    ):

        model_path = (
            MODEL_DIR
            / filename
        )


        if not model_path.is_file():

            raise FileNotFoundError(
                f"Model file not found: {model_path}"
            )


        if model_path.stat().st_size == 0:

            raise ValueError(
                f"Model file is empty: {model_path}"
            )


        return joblib.load(
            model_path
        )


    # ======================================================
    # SAFE VALUE
    # ======================================================

    @staticmethod
    def _get_value(
        obj: Any,
        name: str,
        default: Any = None,
    ) -> Any:

        try:

            value = getattr(
                obj,
                name,
                default,
            )

        except Exception:

            return default


        if value is None:

            return default


        return value


    # ======================================================
    # SAFE FLOAT
    # ======================================================

    @staticmethod
    def _safe_float(
        value: Any,
        default: float = 0.0,
    ) -> float:

        try:

            number = float(
                value
            )


            if not np.isfinite(
                number
            ):

                return default


            return number


        except (
            TypeError,
            ValueError,
        ):

            return default


    # ======================================================
    # SAFE INT
    # ======================================================

    @staticmethod
    def _safe_int(
        value: Any,
        default: int = 0,
    ) -> int:

        try:

            return int(
                float(
                    value
                )
            )


        except (
            TypeError,
            ValueError,
        ):

            return default


    # ======================================================
    # PREPARE FEATURES
    # ======================================================

    def prepare_features(
        self,
        transaction: Any,
    ) -> pd.DataFrame:

        data = {

            "cc_num":
                str(
                    self._get_value(
                        transaction,
                        "cc_num",
                        "",
                    )
                ),

            "merchant":
                str(
                    self._get_value(
                        transaction,
                        "merchant",
                        "Unknown Merchant",
                    )
                ),

            "category":
                str(
                    self._get_value(
                        transaction,
                        "category",
                        "General",
                    )
                ),

            "city":
                str(
                    self._get_value(
                        transaction,
                        "city",
                        "Unknown",
                    )
                ),

            "state":
                str(
                    self._get_value(
                        transaction,
                        "state",
                        "Unknown",
                    )
                ),

            "gender":
                str(
                    self._get_value(
                        transaction,
                        "gender",
                        "Unknown",
                    )
                ),

            "job":
                str(
                    self._get_value(
                        transaction,
                        "job",
                        "Unknown",
                    )
                ),

            "amount":
                self._safe_float(
                    self._get_value(
                        transaction,
                        "amount",
                        0.0,
                    )
                ),

            "zip":
                self._get_value(
                    transaction,
                    "zip",
                    "000000",
                ),

            "lat":
                self._safe_float(
                    self._get_value(
                        transaction,
                        "lat",
                        0.0,
                    )
                ),

            "long":
                self._safe_float(
                    self._get_value(
                        transaction,
                        "long",
                        self._get_value(
                            transaction,
                            "longitude",
                            0.0,
                        ),
                    )
                ),

            "city_pop":
                self._safe_int(
                    self._get_value(
                        transaction,
                        "city_pop",
                        0,
                    )
                ),

            "customer_age":
                self._safe_int(
                    self._get_value(
                        transaction,
                        "customer_age",
                        30,
                    )
                ),

        }


        dataframe = pd.DataFrame(
            [data]
        )


        # ==================================================
        # ENSURE MODEL FEATURES
        # ==================================================

        for column in self.rf_features:

            if column not in dataframe.columns:

                if column in {
                    "amount",
                    "lat",
                    "long",
                }:

                    dataframe[column] = 0.0


                elif column in {
                    "city_pop",
                    "customer_age",
                }:

                    dataframe[column] = 0


                else:

                    dataframe[column] = "Unknown"


        # ==================================================
        # EXACT COLUMN ORDER
        # ==================================================

        dataframe = dataframe[
            self.rf_features
        ]


        return dataframe


    # ======================================================
    # TRANSFORM FEATURES
    # ======================================================

    def transform_features(
        self,
        dataframe: pd.DataFrame,
    ):

        if self.preprocessor is None:

            return dataframe


        X = (
            self.preprocessor.transform(
                dataframe
            )
        )


        return X


    # ======================================================
    # RANDOM FOREST PROBABILITY
    # ======================================================

    def calculate_random_forest_probability(
        self,
        X,
    ) -> float:

        probabilities = (
            self.random_forest.predict_proba(
                X
            )
        )


        probabilities = np.asarray(
            probabilities
        )


        if probabilities.ndim != 2:

            raise ValueError(
                "Invalid Random Forest predict_proba output."
            )


        if probabilities.shape[1] < 2:

            raise ValueError(
                "Random Forest does not appear to be "
                "a binary classification model."
            )


        probability = float(
            probabilities[0][1]
        )


        return max(
            0.0,
            min(
                1.0,
                probability,
            )
        )


    # ======================================================
    # RIVER ANOMALY DETECTION
    # ======================================================

    def calculate_anomaly_score(
        self,
        transaction: Any,
    ) -> dict[str, Any]:

        user_id = self._safe_int(
            self._get_value(
                transaction,
                "user_id",
                0,
            )
        )


        cc_num = str(
            self._get_value(
                transaction,
                "cc_num",
                "",
            )
        )


        transaction_time = (
            self._get_value(
                transaction,
                "transaction_time",
                None,
            )
        )


        merchant = str(
            self._get_value(
                transaction,
                "merchant",
                "Unknown Merchant",
            )
        )


        city = str(
            self._get_value(
                transaction,
                "city",
                "Unknown",
            )
        )


        amount = self._safe_float(
            self._get_value(
                transaction,
                "amount",
                0.0,
            )
        )


        lat = self._safe_float(
            self._get_value(
                transaction,
                "lat",
                0.0,
            )
        )


        longitude = self._safe_float(
            self._get_value(
                transaction,
                "longitude",
                self._get_value(
                    transaction,
                    "long",
                    0.0,
                ),
            )
        )


        device_identifier = (
            self._get_value(
                transaction,
                "device_identifier",
                None,
            )
        )


        result = detect_anomaly(

            user_id=user_id,

            cc_num=cc_num,

            transaction_time=transaction_time,

            merchant=merchant,

            city=city,

            amount=amount,

            lat=lat,

            longitude=longitude,

            device_identifier=device_identifier,

        )


        if result is None:

            result = {}


        anomaly_score = self._safe_float(
            result.get(
                "anomaly_score",
                0.0,
            )
        )


        anomaly_score = max(
            0.0,
            min(
                1.0,
                anomaly_score,
            )
        )


        return {

            "anomaly_score":
                anomaly_score,

            "is_anomaly":
                bool(
                    result.get(
                        "is_anomaly",
                        False,
                    )
                ),

            "history_available":
                bool(
                    result.get(
                        "history_available",
                        False,
                    )
                ),

            "has_transaction_history":
                bool(
                    result.get(
                        "has_transaction_history",
                        False,
                    )
                ),

            "history_count":
                self._safe_int(
                    result.get(
                        "history_count",
                        0,
                    )
                ),

            "behavioral_features":
                result.get(
                    "behavioral_features"
                ),

            "river_model_updated":
                bool(
                    result.get(
                        "model_updated",
                        result.get(
                            "river_model_updated",
                            False,
                        ),
                    )
                ),

            "river_model_path":
                str(
                    self.river_model_path
                ),

        }


    # ======================================================
    # FINAL RISK
    # ======================================================

    @staticmethod
    def calculate_final_risk(
        fraud_probability: float,
        anomaly_score: float,
    ) -> float:

        final_score = (

            fraud_probability
            * RANDOM_FOREST_WEIGHT

            +

            anomaly_score
            * RIVER_ANOMALY_WEIGHT

        )


        return max(
            0.0,
            min(
                1.0,
                final_score,
            )
        )


    # ======================================================
    # RISK LEVEL
    # ======================================================

    @staticmethod
    def determine_risk_level(
        risk_score: float,
    ) -> str:

        score = (
            risk_score * 100
        )


        if score >= 90:

            return "CRITICAL"


        if score >= 80:

            return "HIGH"


        if score >= 50:

            return "MEDIUM"


        return "LOW"


    # ======================================================
    # PREDICTION
    # ======================================================

    @staticmethod
    def determine_prediction(
        risk_score: float,
    ) -> int:

        return (
            1
            if risk_score >= 0.50
            else 0
        )


    # ======================================================
    # CONFIDENCE
    # ======================================================

    @staticmethod
    def calculate_confidence(
        fraud_probability: float,
    ) -> float:

        return round(

            max(
                fraud_probability,
                1.0 - fraud_probability,
            )
            * 100,

            2,

        )


    # ======================================================
    # INITIALIZE SHAP
    # ======================================================

    def _initialize_shap(self):

        self.shap_explainer = None


        try:

            import shap

        except ImportError:

            print(
                "SHAP is not installed."
            )

            return


        # ==================================================
        # LOAD SAVED EXPLAINER
        # ==================================================

        if (
            SHAP_EXPLAINER_PATH.is_file()
            and
            SHAP_EXPLAINER_PATH.stat().st_size > 0
        ):

            try:

                loaded_explainer = (
                    joblib.load(
                        SHAP_EXPLAINER_PATH
                    )
                )


                if isinstance(
                    loaded_explainer,
                    shap.TreeExplainer,
                ):

                    self.shap_explainer = (
                        loaded_explainer
                    )


                    print(
                        "Persisted SHAP TreeExplainer loaded successfully."
                    )


                    print(
                        f"SHAP file: {SHAP_EXPLAINER_PATH}"
                    )


                    return


                print(
                    "Saved SHAP object is not a TreeExplainer."
                )


            except Exception as exc:

                print(
                    "Saved SHAP explainer could not be loaded:"
                )

                print(
                    repr(exc)
                )


        # ==================================================
        # FALLBACK
        # ==================================================

        try:

            self.shap_explainer = (
                shap.TreeExplainer(
                    self.random_forest
                )
            )


            print(
                "SHAP TreeExplainer created successfully "
                "from Random Forest classifier."
            )


        except Exception as exc:

            self.shap_explainer = None


            print(
                "SHAP TreeExplainer initialization failed:"
            )


            print(
                repr(exc)
            )


    # ======================================================
    # GET SHAP EXPLAINER
    # ======================================================

    def get_shap_explainer(self):

        if self.shap_explainer is not None:

            return self.shap_explainer


        self._initialize_shap()


        return self.shap_explainer


    # ======================================================
    # NORMALIZE SHAP VALUES
    # ======================================================

    @staticmethod
    def _normalize_shap_values(
        shap_values,
        feature_count: int,
    ):

        try:

            # ==================================================
            # OLD SHAP LIST FORMAT
            # ==================================================

            if isinstance(
                shap_values,
                list,
            ):

                if len(
                    shap_values
                ) == 0:

                    return None


                if len(
                    shap_values
                ) > 1:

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
                dtype=np.float64,
            )


            # ==================================================
            # SHAP 0.52+
            # ==================================================
            # Typical binary RF shape:
            #
            # (samples, features, classes)
            #
            # Example:
            #
            # (1, 3137, 2)
            # ==================================================

            if values.ndim == 3:

                if (
                    values.shape[0] == 1
                    and
                    values.shape[1] == feature_count
                ):

                    values = values[
                        0,
                        :,
                        1
                    ]


                elif (
                    values.shape[0] == 1
                    and
                    values.shape[2] == feature_count
                ):

                    values = values[
                        0,
                        1,
                        :
                    ]


                elif (
                    values.shape[1] == feature_count
                    and
                    values.shape[2] == 2
                ):

                    values = values[
                        0,
                        :,
                        1
                    ]


                else:

                    return None


            # ==================================================
            # 2D
            # ==================================================

            if values.ndim == 2:

                if (
                    values.shape[0]
                    == feature_count
                ):

                    if values.shape[1] > 1:

                        values = values[
                            :,
                            1
                        ]

                    else:

                        values = values[
                            :,
                            0
                        ]


                elif (
                    values.shape[0] == 1
                    and
                    values.shape[1]
                    == feature_count
                ):

                    values = values[0]


                elif (
                    values.shape[1]
                    == feature_count
                ):

                    values = values[0]


                else:

                    return None


            # ==================================================
            # 1D
            # ==================================================

            if values.ndim != 1:

                return None


            if len(values) != feature_count:

                return None


            values = np.asarray(
                values,
                dtype=np.float64,
            )


            values = np.nan_to_num(
                values,
                nan=0.0,
                posinf=0.0,
                neginf=0.0,
            )


            return values


        except Exception as exc:

            print(
                "SHAP normalization failed:"
            )

            print(
                repr(exc)
            )


            return None


    # ======================================================
    # SHAP FEATURE NAMES
    # ======================================================

    def get_shap_feature_names(
        self,
        dataframe: pd.DataFrame,
        X,
    ) -> list[str]:

        feature_count = int(
            X.shape[1]
        )


        if self.preprocessor is not None:

            try:

                names = list(
                    self.preprocessor
                    .get_feature_names_out()
                )


                if len(names) == feature_count:

                    return [
                        str(name)
                        for name in names
                    ]


            except Exception as exc:

                print(
                    "Unable to obtain SHAP feature names:",
                    repr(exc)
                )


        if len(
            self.rf_features
        ) == feature_count:

            return [
                str(name)
                for name in self.rf_features
            ]


        dataframe_names = [
            str(column)
            for column in dataframe.columns
        ]


        if len(
            dataframe_names
        ) == feature_count:

            return dataframe_names


        return [

            f"feature_{index}"

            for index in range(
                feature_count
            )

        ]


    # ======================================================
    # SOURCE FEATURE
    # ======================================================

    @staticmethod
    def _source_feature(
        name: str,
    ) -> str:

        value = str(
            name
        )


        if "__" in value:

            value = value.split(
                "__",
                1
            )[1]


        known_features = [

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


        for feature in known_features:

            if value == feature:

                return feature


            if value.startswith(
                feature + "_"
            ):

                return feature


        return value


    # ======================================================
    # SHAP DISPLAY VALUE
    # ======================================================

    def _shap_display_value(
        self,
        dataframe: pd.DataFrame,
        feature: str,
    ) -> str:

        source_feature = (
            self._source_feature(
                feature
            )
        )


        if (
            source_feature
            not in dataframe.columns
        ):

            return "N/A"


        value = dataframe.iloc[0][
            source_feature
        ]


        if pd.isna(value):

            return "Missing"


        if source_feature == "amount":

            return f"{float(value):.2f}"


        if source_feature in {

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

            except Exception:

                return str(value)


        if source_feature in {

            "lat",
            "long",

        }:

            try:

                return f"{float(value):.6f}"

            except Exception:

                return str(value)


        return str(value)


    # ======================================================
    # SHAP SUMMARY
    # ======================================================

    def calculate_shap_summary(
        self,
        dataframe: pd.DataFrame,
        X,
    ) -> dict[str, Any]:

        result = {

            "available": False,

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

            "top_factors":
                [],

            "features":
                [],

            "summary":
                {},

            "text":
                "",

        }


        try:

            import shap

        except ImportError:

            result["error"] = (
                "SHAP package is not installed."
            )

            return result


        try:

            explainer = (
                self.get_shap_explainer()
            )


            if explainer is None:

                result["error"] = (
                    "SHAP TreeExplainer could not "
                    "be created."
                )

                return result


            # ==================================================
            # CONVERT SPARSE MATRIX TO DENSE
            # ==================================================

            shap_input = X


            if hasattr(
                shap_input,
                "toarray",
            ):

                shap_input = (
                    shap_input.toarray()
                )


            shap_input = np.asarray(
                shap_input,
                dtype=np.float64,
            )


            if shap_input.ndim == 1:

                shap_input = (
                    shap_input.reshape(
                        1,
                        -1,
                    )
                )


            feature_count = (
                shap_input.shape[1]
            )


            # ==================================================
            # VERIFY RF FEATURE COUNT
            # ==================================================

            expected_feature_count = None


            try:

                expected_feature_count = int(
                    self.random_forest.n_features_in_
                )

            except Exception:

                expected_feature_count = None


            if (
                expected_feature_count is not None
                and
                feature_count
                != expected_feature_count
            ):

                result["error"] = (
                    "SHAP input feature count mismatch: "
                    f"received {feature_count}, "
                    f"expected {expected_feature_count}."
                )

                return result


            # ==================================================
            # CALCULATE SHAP VALUES
            # ==================================================

            shap_values = (
                explainer.shap_values(
                    shap_input
                )
            )


            normalized_values = (
                self._normalize_shap_values(
                    shap_values,
                    feature_count,
                )
            )


            if normalized_values is None:

                result["error"] = (
                    "Unable to normalize SHAP values."
                )

                return result


            # ==================================================
            # FEATURE NAMES
            # ==================================================

            feature_names = (
                self.get_shap_feature_names(
                    dataframe,
                    shap_input,
                )
            )


            if len(feature_names) != len(
                normalized_values
            ):

                count = min(
                    len(feature_names),
                    len(normalized_values),
                )


                feature_names = (
                    feature_names[:count]
                )


                normalized_values = (
                    normalized_values[:count]
                )


            # ==================================================
            # MODEL FRAUD PROBABILITY
            # ==================================================

            probability = None


            try:

                probability = float(

                    self.random_forest
                    .predict_proba(
                        shap_input
                    )[0][1]

                )


                probability = max(
                    0.0,
                    min(
                        1.0,
                        probability,
                    )
                )


            except Exception as exc:

                print(
                    "SHAP probability calculation failed:",
                    repr(exc)
                )


            # ==================================================
            # BASE VALUE
            # ==================================================

            base_value = None


            try:

                expected_value = (
                    explainer.expected_value
                )


                expected_value = np.asarray(
                    expected_value
                )


                if expected_value.ndim == 0:

                    base_value = float(
                        expected_value
                    )


                elif expected_value.size >= 2:

                    base_value = float(
                        expected_value.reshape(
                            -1
                        )[1]
                    )


                elif expected_value.size == 1:

                    base_value = float(
                        expected_value.reshape(
                            -1
                        )[0]
                    )


            except Exception as exc:

                print(
                    "SHAP base value unavailable:",
                    repr(exc)
                )


            # ==================================================
            # TRANSFORMED FEATURES
            # ==================================================

            transformed_features = []


            for (
                feature_name,
                impact,
            ) in zip(
                feature_names,
                normalized_values,
            ):

                impact = self._safe_float(
                    impact,
                    0.0,
                )


                if not np.isfinite(
                    impact
                ):

                    continue


                source_feature = (
                    self._source_feature(
                        feature_name
                    )
                )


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


                transformed_features.append({

                    "feature":
                        source_feature,

                    "transformed_feature":
                        str(feature_name),

                    "value":
                        self._shap_display_value(
                            dataframe,
                            source_feature,
                        ),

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

                })


            # ==================================================
            # AGGREGATE ONE-HOT FEATURES
            # ==================================================

            aggregated = {}


            for item in transformed_features:

                source = item[
                    "feature"
                ]


                if source not in aggregated:

                    aggregated[source] = {

                        "feature":
                            source,

                        "value":
                            item["value"],

                        "impact":
                            0.0,

                    }


                aggregated[source][
                    "impact"
                ] += item[
                    "impact"
                ]


            aggregated_features = []


            for item in aggregated.values():

                impact = float(
                    item["impact"]
                )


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


                aggregated_features.append({

                    "feature":
                        item["feature"],

                    "value":
                        item["value"],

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

                })


            # ==================================================
            # SORT
            # ==================================================

            aggregated_features.sort(

                key=lambda item:
                    item[
                        "absolute_impact"
                    ],

                reverse=True,

            )


            # ==================================================
            # TOP 10
            # ==================================================

            top_features = (
                aggregated_features[:10]
            )


            if not top_features:

                result["error"] = (
                    "No SHAP factors were produced."
                )

                return result


            # ==================================================
            # SUMMARY MAP
            # ==================================================

            summary_map = {

                item["feature"]:
                    item["impact"]

                for item in top_features

            }


            # ==================================================
            # READABLE TEXT
            # ==================================================

            readable_parts = []


            for item in top_features:

                readable_parts.append(

                    f"{item['feature']}="
                    f"{item['impact']:.4f}"

                )


            readable_summary = ", ".join(
                readable_parts
            )


            # ==================================================
            # FINAL SHAP RESULT
            # ==================================================

            result = {

                "available":
                    True,

                "method":
                    "SHAP TreeExplainer",

                "explainer_path":
                    str(
                        SHAP_EXPLAINER_PATH
                    ),

                "model":
                    "Random Forest",

                "explained_class":
                    "fraud",

                "base_value":
                    base_value,

                "model_fraud_probability":
                    (
                        round(
                            probability,
                            6,
                        )
                        if probability is not None
                        else None
                    ),

                "top_factors":
                    top_features,

                "features":
                    top_features,

                "summary":
                    summary_map,

                "text":
                    readable_summary,

            }


            print("=" * 60)

            print(
                "SHAP EXPLANATION GENERATED"
            )

            print(
                readable_summary
            )

            print("=" * 60)


            return result


        except Exception as exc:

            print("=" * 60)

            print(
                "SHAP CALCULATION FAILED"
            )

            print(
                repr(exc)
            )

            print("=" * 60)


            result["error"] = str(
                exc
            )


            return result


    # ======================================================
    # PREDICT
    # ======================================================

    def predict(
        self,
        transaction: Any,
    ) -> dict[str, Any]:

        start_time = (
            time.perf_counter()
        )


        # ==================================================
        # RAW FEATURES
        # ==================================================

        dataframe = (
            self.prepare_features(
                transaction
            )
        )


        # ==================================================
        # TRANSFORM
        # ==================================================

        X = (
            self.transform_features(
                dataframe
            )
        )


        # ==================================================
        # RANDOM FOREST
        # ==================================================

        fraud_probability = (
            self.calculate_random_forest_probability(
                X
            )
        )


        # ==================================================
        # RIVER
        # ==================================================

        river_result = (
            self.calculate_anomaly_score(
                transaction
            )
        )


        anomaly_score = (
            river_result[
                "anomaly_score"
            ]
        )


        # ==================================================
        # FINAL RISK
        # ==================================================

        final_risk_score = (
            self.calculate_final_risk(

                fraud_probability,

                anomaly_score,

            )
        )


        # ==================================================
        # PREDICTION
        # ==================================================

        prediction = (
            self.determine_prediction(
                final_risk_score
            )
        )


        # ==================================================
        # RISK LEVEL
        # ==================================================

        risk_level = (
            self.determine_risk_level(
                final_risk_score
            )
        )


        # ==================================================
        # CONFIDENCE
        # ==================================================

        confidence_score = (
            self.calculate_confidence(
                fraud_probability
            )
        )


        # ==================================================
        # LABEL
        # ==================================================

        label = (

            "Fraud"

            if prediction == 1

            else "Legitimate"

        )


        # ==================================================
        # SHAP
        # ==================================================

        shap_explanation = (
            self.calculate_shap_summary(

                dataframe,

                X,

            )
        )


        # ==================================================
        # PROCESSING TIME
        # ==================================================

        processing_time_ms = int(

            (
                time.perf_counter()
                -
                start_time
            )
            * 1000

        )


        # ==================================================
        # RESULT
        # ==================================================

        return {

            "prediction":
                prediction,

            "label":
                label,

            "fraud_probability":
                round(
                    fraud_probability,
                    6,
                ),

            "anomaly_score":
                round(
                    anomaly_score,
                    6,
                ),

            "risk_score":
                round(
                    final_risk_score * 100,
                    2,
                ),

            "risk_level":
                risk_level,

            "confidence_score":
                confidence_score,

            "shap_summary":
                shap_explanation,

            "shap_explanation":
                shap_explanation,

            "model_name":
                "Random Forest + River",

            "processing_time_ms":
                processing_time_ms,

            "random_forest_probability":
                round(
                    fraud_probability,
                    6,
                ),

            "random_forest_percentage":
                round(
                    fraud_probability * 100,
                    2,
                ),

            "anomaly_percentage":
                round(
                    anomaly_score * 100,
                    2,
                ),

            "is_anomaly":
                river_result[
                    "is_anomaly"
                ],

            "history_available":
                river_result[
                    "history_available"
                ],

            "has_transaction_history":
                river_result[
                    "has_transaction_history"
                ],

            "history_count":
                river_result[
                    "history_count"
                ],

            "behavioral_features":
                river_result[
                    "behavioral_features"
                ],

            "river_model_updated":
                river_result[
                    "river_model_updated"
                ],

            "river_model_path":
                river_result[
                    "river_model_path"
                ],

            "final_risk_percentage":
                round(
                    final_risk_score * 100,
                    2,
                ),

            # ==================================================
            # UPDATED ENSEMBLE WEIGHTS
            # ==================================================

            "random_forest_weight":
                RANDOM_FOREST_WEIGHT,

            "anomaly_weight":
                RIVER_ANOMALY_WEIGHT,

        }


# ==========================================================
# GLOBAL FRAUD SERVICE
# ==========================================================

fraud_service = FraudService()


# ==========================================================
# PREDICT PAYLOAD
# ==========================================================

def predict_payload(
    payload: Any,
) -> dict[str, Any]:

    result = (
        fraud_service.predict(
            payload
        )
    )


    return {

        "transaction_id":
            getattr(
                payload,
                "transaction_id",
                None,
            ),

        "prediction":
            result[
                "label"
            ],

        "fraud_probability":
            result[
                "fraud_probability"
            ],

        "anomaly_score":
            result[
                "anomaly_score"
            ],

        "risk_score":
            result[
                "risk_score"
            ],

        "confidence_score":
            result[
                "confidence_score"
            ],

        "risk_level":
            result[
                "risk_level"
            ],

        "shap_summary":
            result[
                "shap_summary"
            ],

        "shap_explanation":
            result[
                "shap_explanation"
            ],

        "model_name":
            result[
                "model_name"
            ],

        "processing_time_ms":
            result[
                "processing_time_ms"
            ],

        "random_forest_probability":
            result[
                "random_forest_probability"
            ],

        "random_forest_percentage":
            result[
                "random_forest_percentage"
            ],

        "anomaly_percentage":
            result[
                "anomaly_percentage"
            ],

        "final_risk_percentage":
            result[
                "final_risk_percentage"
            ],

        "random_forest_weight":
            result[
                "random_forest_weight"
            ],

        "anomaly_weight":
            result[
                "anomaly_weight"
            ],

        "is_anomaly":
            result[
                "is_anomaly"
            ],

        "history_available":
            result[
                "history_available"
            ],

        "has_transaction_history":
            result[
                "has_transaction_history"
            ],

        "history_count":
            result[
                "history_count"
            ],

        "behavioral_features":
            result[
                "behavioral_features"
            ],

        "river_model_updated":
            result[
                "river_model_updated"
            ],

        "river_model_path":
            result[
                "river_model_path"
            ],

    }


# ==========================================================
# PERSIST PREDICTION
# ==========================================================

def persist_prediction(
    db: Session,
    transaction: Transaction,
    prediction_data: dict[str, Any],
):

    prediction_value = (

        1

        if prediction_data.get(
            "prediction"
        ) == "Fraud"

        else 0

    )


    # ======================================================
    # UPDATE TRANSACTION
    # ======================================================

    transaction.is_fraud = (
        prediction_value == 1
    )


    transaction.status = (

        "BLOCKED"

        if prediction_value == 1

        else "APPROVED"

    )


    transaction.fraud_probability = (
        FraudService._safe_float(
            prediction_data.get(
                "fraud_probability",
                0.0,
            )
        )
    )


    transaction.anomaly_score = (
        FraudService._safe_float(
            prediction_data.get(
                "anomaly_score",
                0.0,
            )
        )
    )


    transaction.risk_score = (
        FraudService._safe_float(
            prediction_data.get(
                "risk_score",
                0.0,
            )
        )
    )


    transaction.risk_level = (
        prediction_data.get(
            "risk_level",
            "LOW",
        )
    )


    # ======================================================
    # FIND EXISTING PREDICTION
    # ======================================================

    prediction = (

        db.query(
            Prediction
        )

        .filter(

            Prediction.transaction_id
            ==
            transaction.transaction_id

        )

        .first()

    )


    # ======================================================
    # SHAP
    # ======================================================

    shap_explanation = (
        prediction_data.get(
            "shap_explanation"
        )
    )


    if shap_explanation is None:

        shap_explanation = (
            prediction_data.get(
                "shap_summary"
            )
        )


    if isinstance(
        shap_explanation,
        str,
    ):

        shap_explanation = {

            "available":
                True,

            "summary":
                shap_explanation,

        }


    # ======================================================
    # CREATE PREDICTION
    # ======================================================

    if prediction is None:

        prediction = Prediction(

            transaction_id=(
                transaction.transaction_id
            ),

            user_id=(
                transaction.user_id
            ),

            prediction=(
                prediction_data.get(
                    "prediction",
                    "Legitimate",
                )
            ),

            fraud_probability=(
                FraudService._safe_float(
                    prediction_data.get(
                        "fraud_probability",
                        0.0,
                    )
                )
            ),

            confidence_score=(
                FraudService._safe_float(
                    prediction_data.get(
                        "confidence_score",
                        0.0,
                    )
                )
            ),

            anomaly_score=(
                FraudService._safe_float(
                    prediction_data.get(
                        "anomaly_score",
                        0.0,
                    )
                )
            ),

            risk_score=(
                FraudService._safe_float(
                    prediction_data.get(
                        "risk_score",
                        0.0,
                    )
                )
            ),

            risk_level=(
                prediction_data.get(
                    "risk_level",
                    "LOW",
                )
            ),

            model_name=(
                prediction_data.get(
                    "model_name",
                    "Random Forest + River",
                )
            ),

            shap_explanation=(
                shap_explanation
            ),

        )


        db.add(
            prediction
        )


    else:

        prediction.prediction = (
            prediction_data.get(
                "prediction",
                "Legitimate",
            )
        )


        prediction.user_id = (
            transaction.user_id
        )


        prediction.fraud_probability = (
            FraudService._safe_float(
                prediction_data.get(
                    "fraud_probability",
                    0.0,
                )
            )
        )


        prediction.confidence_score = (
            FraudService._safe_float(
                prediction_data.get(
                    "confidence_score",
                    0.0,
                )
            )
        )


        prediction.anomaly_score = (
            FraudService._safe_float(
                prediction_data.get(
                    "anomaly_score",
                    0.0,
                )
            )
        )


        prediction.risk_score = (
            FraudService._safe_float(
                prediction_data.get(
                    "risk_score",
                    0.0,
                )
            )
        )


        prediction.risk_level = (
            prediction_data.get(
                "risk_level",
                "LOW",
            )
        )


        prediction.model_name = (
            prediction_data.get(
                "model_name",
                "Random Forest + River",
            )
        )


        prediction.shap_explanation = (
            shap_explanation
        )


    # ======================================================
    # FRAUD ALERT
    # ======================================================

    if prediction_value == 1:

        existing_alert = (

            db.query(
                FraudAlert
            )

            .filter(

                FraudAlert.transaction_id
                ==
                transaction.transaction_id

            )

            .first()

        )


        if existing_alert is None:

            risk_score = (
                FraudService._safe_float(
                    prediction_data.get(
                        "risk_score",
                        0.0,
                    )
                )
            )


            risk_level = (
                prediction_data.get(
                    "risk_level",
                    "LOW",
                )
            )


            alert = FraudAlert(

                transaction_id=(
                    transaction.transaction_id
                ),

                user_id=(
                    transaction.user_id
                ),

                fraud_probability=(
                    FraudService._safe_float(
                        prediction_data.get(
                            "fraud_probability",
                            0.0,
                        )
                    )
                ),

                anomaly_score=(
                    FraudService._safe_float(
                        prediction_data.get(
                            "anomaly_score",
                            0.0,
                        )
                    )
                ),

                risk_score=(
                    risk_score
                ),

                risk_level=(
                    risk_level
                ),

                reason=(

                    f"Transaction flagged as "
                    f"{prediction_data.get('prediction', 'Fraud')} "
                    f"with a risk score of "
                    f"{risk_score:.2f}%."

                ),

                status="OPEN",

            )


            db.add(
                alert
            )


    # ======================================================
    # SINGLE COMMIT
    # ======================================================

    db.commit()


    db.refresh(
        transaction
    )


    db.refresh(
        prediction
    )


    return prediction