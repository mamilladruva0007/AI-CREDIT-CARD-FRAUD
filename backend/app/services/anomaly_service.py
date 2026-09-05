from pathlib import Path

import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_DIR = PROJECT_ROOT / "ml" / "models"


class AnomalyService:

    def __init__(self):
        self.model = joblib.load(MODEL_DIR / "isolation_forest.pkl")
        self.preprocessor = joblib.load(MODEL_DIR / "preprocessor.pkl")

    def preprocess(self, features: dict):
        df = pd.DataFrame([features])
        return self.preprocessor.transform(df)

    def detect(self, features: dict):

        X = self.preprocess(features)

        prediction = int(self.model.predict(X)[0])

        score = float(self.model.decision_function(X)[0])

        return {
            "prediction": prediction,
            "is_anomaly": prediction == -1,
            "anomaly_score": round(score, 4),
            "severity": self.get_severity(score),
        }

    @staticmethod
    def get_severity(score: float):

        if score < -0.20:
            return "CRITICAL"

        if score < -0.10:
            return "HIGH"

        if score < 0:
            return "MEDIUM"

        return "LOW"


anomaly_service = AnomalyService()
