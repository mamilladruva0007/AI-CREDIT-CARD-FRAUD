from pathlib import Path
import joblib

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

preprocessor = joblib.load(
    MODEL_DIR / "preprocessor.pkl"
)

print("=" * 60)
print("Expected Features")
print("=" * 60)

print(preprocessor.feature_names_in_)

print()

print("Total Features :", len(preprocessor.feature_names_in_))