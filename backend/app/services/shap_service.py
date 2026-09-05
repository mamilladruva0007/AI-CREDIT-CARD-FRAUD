from pathlib import Path

import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_DIR = PROJECT_ROOT / "ml" / "models"


class ShapService:

    def __init__(self):

        self.explainer = self._load_model(
            "shap_explainer.pkl"
        )

        self.preprocessor = self._load_model(
            "preprocessor.pkl"
        )

    def _load_model(self, filename: str):

        model_path = MODEL_DIR / filename

        if not model_path.exists():
            raise FileNotFoundError(
                f"Model not found: {model_path}"
            )

        return joblib.load(model_path)

    def preprocess(self, features: dict):

        df = pd.DataFrame([features])

        return self.preprocessor.transform(df)

    def explain(self, features: dict):

        X = self.preprocess(features)

        shap_values = self.explainer.shap_values(X)

        if isinstance(shap_values, list):
            values = shap_values[1][0]
        else:
            values = shap_values[0]

        feature_names = self._get_feature_names()

        explanation = []

        for feature, impact in zip(feature_names, values):

            explanation.append(
                {
                    "feature": feature,
                    "impact": round(
                        float(impact),
                        6,
                    ),
                }
            )

        explanation.sort(
            key=lambda x: abs(x["impact"]),
            reverse=True,
        )

        return explanation

    def top_features(
        self,
        features: dict,
        top_n: int = 10,
    ):

        return self.explain(features)[:top_n]

    def summary(
        self,
        features: dict,
        top_n: int = 5,
    ):

        top = self.top_features(
            features,
            top_n,
        )

        return [
            f"{item['feature']} ({item['impact']:+.4f})"
            for item in top
        ]

    def _get_feature_names(self):

        try:

            return list(
                self.preprocessor.get_feature_names_out()
            )

        except Exception:

            return [
                f"feature_{i}"
                for i in range(
                    self.preprocessor.transform(
                        pd.DataFrame([{}])
                    ).shape[1]
                )
            ]


shap_service = ShapService()
