from pathlib import Path

import pandas as pd

from ml.behavior.behavioral_features import (
    generate_behavioral_features,
)


BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent.parent
)

DATASET_DIR = BASE_DIR / "dataset"

INPUT_FILE = DATASET_DIR / "fraudTrain.csv"


if __name__ == "__main__":

    print("=" * 60)
    print("Behavioral Feature Engineering Test")
    print("=" * 60)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(
        INPUT_FILE,
        nrows=1000,
    )

    result = generate_behavioral_features(
        df
    )

    print()
    print("Behavioral Features:")
    print()

    print(
        result.head(10).to_string(
            index=False
        )
    )

    print()
    print("=" * 60)
    print(
        "Feature Count:",
        len(result.columns)
    )
    print("=" * 60)