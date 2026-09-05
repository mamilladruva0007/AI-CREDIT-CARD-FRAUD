
from pathlib import Path

import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent.parent

MODEL_DIR = BASE_DIR / "models"

TRAIN_BASE_FILE = MODEL_DIR / "train_features.pkl"
TEST_BASE_FILE = MODEL_DIR / "test_features.pkl"

TRAIN_BEHAVIORAL_FILE = MODEL_DIR / "train_behavioral_features.pkl"
TEST_BEHAVIORAL_FILE = MODEL_DIR / "test_behavioral_features.pkl"

TRAIN_OUTPUT = MODEL_DIR / "train_final_features.pkl"
TEST_OUTPUT = MODEL_DIR / "test_final_features.pkl"


MERGE_KEYS = [
    "cc_num",
    "transaction_time",
]


BEHAVIORAL_FEATURES = [
    "transaction_frequency_1h",
    "transaction_frequency_24h",
    "average_transaction_amount",
    "amount_deviation",
    "distance_from_usual_location",
    "new_merchant_indicator",
    "new_city_indicator",
    "new_device_indicator",
    "time_since_previous_transaction",
]


class BehavioralFeatureMerger:

    @staticmethod
    def validate_columns(
        df: pd.DataFrame,
        required_columns: list[str],
        dataset_name: str,
    ):

        missing = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing:
            raise ValueError(
                f"{dataset_name} is missing required columns: "
                + ", ".join(missing)
            )

    @staticmethod
    def prepare_base_features(
        df: pd.DataFrame,
    ) -> pd.DataFrame:

        print("Preparing base features...")

        df = df.copy()

        BehavioralFeatureMerger.validate_columns(
            df,
            MERGE_KEYS + ["is_fraud"],
            "Base features",
        )

        df = df.loc[:, ~df.columns.duplicated()].copy()

        df["cc_num"] = (
            df["cc_num"]
            .astype(str)
            .str.strip()
        )

        df["transaction_time"] = pd.to_datetime(
            df["transaction_time"],
            errors="coerce",
        )

        if df["transaction_time"].isna().any():
            count = int(
                df["transaction_time"].isna().sum()
            )

            raise ValueError(
                f"Base features contain {count} invalid "
                "transaction_time values."
            )

        return df.reset_index(drop=True)

    @staticmethod
    def prepare_behavioral_features(
        df: pd.DataFrame,
    ) -> pd.DataFrame:

        print("Preparing behavioral features...")

        df = df.copy()

        BehavioralFeatureMerger.validate_columns(
            df,
            MERGE_KEYS + BEHAVIORAL_FEATURES,
            "Behavioral features",
        )

        df = df.loc[:, ~df.columns.duplicated()].copy()

        df["cc_num"] = (
            df["cc_num"]
            .astype(str)
            .str.strip()
        )

        df["transaction_time"] = pd.to_datetime(
            df["transaction_time"],
            errors="coerce",
        )

        if df["transaction_time"].isna().any():
            count = int(
                df["transaction_time"].isna().sum()
            )

            raise ValueError(
                f"Behavioral features contain {count} invalid "
                "transaction_time values."
            )

        for feature in BEHAVIORAL_FEATURES:

            df[feature] = pd.to_numeric(
                df[feature],
                errors="coerce",
            )

        return df.reset_index(drop=True)

    @staticmethod
    def resolve_duplicate_keys(
        df: pd.DataFrame,
        dataset_name: str,
    ) -> pd.DataFrame:

        duplicate_mask = df.duplicated(
            MERGE_KEYS,
            keep=False,
        )

        duplicate_count = int(
            duplicate_mask.sum()
        )

        if duplicate_count == 0:
            return df

        duplicate_keys = (
            df.loc[
                duplicate_mask,
                MERGE_KEYS,
            ]
            .drop_duplicates()
        )

        print(
            f"{dataset_name}: "
            f"{duplicate_count} rows belong to duplicate "
            f"transaction keys."
        )

        print(
            f"{dataset_name}: "
            f"{len(duplicate_keys)} duplicate keys detected."
        )

        print(
            f"{dataset_name}: "
            "Keeping the first occurrence of each transaction key."
        )

        df = (
            df
            .drop_duplicates(
                MERGE_KEYS,
                keep="first",
            )
            .reset_index(drop=True)
        )

        return df

    @staticmethod
    def merge(
        base_df: pd.DataFrame,
        behavioral_df: pd.DataFrame,
    ) -> pd.DataFrame:

        base_df = (
            BehavioralFeatureMerger
            .prepare_base_features(base_df)
        )

        behavioral_df = (
            BehavioralFeatureMerger
            .prepare_behavioral_features(
                behavioral_df
            )
        )

        print("Checking transaction keys...")

        print(
            "Base Rows      :",
            len(base_df),
        )

        print(
            "Behavioral Rows:",
            len(behavioral_df),
        )

        base_df = (
            BehavioralFeatureMerger
            .resolve_duplicate_keys(
                base_df,
                "Base features",
            )
        )

        behavioral_df = (
            BehavioralFeatureMerger
            .resolve_duplicate_keys(
                behavioral_df,
                "Behavioral features",
            )
        )

        print("Merging by transaction keys...")

        print(
            "Merge Keys:",
            MERGE_KEYS,
        )

        behavioral_columns = (
            MERGE_KEYS
            + BEHAVIORAL_FEATURES
        )

        behavioral_for_merge = behavioral_df[
            behavioral_columns
        ].copy()

        merged = base_df.merge(
            behavioral_for_merge,
            on=MERGE_KEYS,
            how="left",
            sort=False,
            validate="one_to_one",
            indicator=True,
        )

        missing_behavioral = (
            merged["_merge"] != "both"
        )

        missing_count = int(
            missing_behavioral.sum()
        )

        if missing_count > 0:

            print(
                f"WARNING: {missing_count} base transactions "
                "did not receive behavioral features."
            )

            missing_examples = (
                merged.loc[
                    missing_behavioral,
                    MERGE_KEYS,
                ]
                .head(10)
            )

            print(
                "First missing transaction keys:"
            )

            print(
                missing_examples.to_string(
                    index=False
                )
            )

            raise ValueError(
                f"{missing_count} base transactions could not "
                "be matched with behavioral features."
            )

        merged = merged.drop(
            columns=["_merge"]
        )

        for feature in BEHAVIORAL_FEATURES:

            merged[feature] = (
                merged[feature]
                .fillna(0.0)
            )

        final_columns = (
            [
                "cc_num",
                "transaction_time",
            ]
            + [
                column
                for column in base_df.columns
                if column not in MERGE_KEYS
            ]
            + BEHAVIORAL_FEATURES
        )

        final_columns = list(
            dict.fromkeys(final_columns)
        )

        merged = merged[
            [
                column
                for column in final_columns
                if column in merged.columns
            ]
        ]

        merged = merged.reset_index(
            drop=True
        )

        print(
            "Merged Shape:",
            merged.shape,
        )

        print(
            "Final Columns:",
            merged.columns.tolist(),
        )

        return merged

    @staticmethod
    def process_file(
        base_file: Path,
        behavioral_file: Path,
        output_file: Path,
    ):

        print("=" * 70)

        print(
            "BEHAVIORAL FEATURE MERGE"
        )

        print("=" * 70)

        print(
            "Base File      :",
            base_file.name,
        )

        print(
            "Behavioral File:",
            behavioral_file.name,
        )

        print("=" * 70)

        if not base_file.exists():

            raise FileNotFoundError(
                f"Base feature file not found: {base_file}"
            )

        if not behavioral_file.exists():

            raise FileNotFoundError(
                f"Behavioral feature file not found: "
                f"{behavioral_file}"
            )

        base_df = joblib.load(
            base_file
        )

        behavioral_df = joblib.load(
            behavioral_file
        )

        if not isinstance(
            base_df,
            pd.DataFrame,
        ):

            raise TypeError(
                "Base feature file does not contain "
                "a pandas DataFrame."
            )

        if not isinstance(
            behavioral_df,
            pd.DataFrame,
        ):

            raise TypeError(
                "Behavioral feature file does not contain "
                "a pandas DataFrame."
            )

        print(
            "Base Shape:",
            base_df.shape,
        )

        print(
            "Behavioral Shape:",
            behavioral_df.shape,
        )

        merged = (
            BehavioralFeatureMerger
            .merge(
                base_df,
                behavioral_df,
            )
        )

        output_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        joblib.dump(
            merged,
            output_file,
        )

        print()

        print(
            "Saved:",
            output_file,
        )

        print()

        print(
            "Final Dataset Shape:",
            merged.shape,
        )

        print()

    @staticmethod
    def verify_output(
        output_file: Path,
    ):

        print("=" * 70)

        print(
            "VERIFYING FINAL DATASET"
        )

        print("=" * 70)

        df = joblib.load(
            output_file
        )

        print(
            "Shape:",
            df.shape,
        )

        print(
            "Columns:"
        )

        for index, column in enumerate(
            df.columns,
            start=1,
        ):

            print(
                f"{index:02d}. {column}"
            )

        missing_features = [
            feature
            for feature in BEHAVIORAL_FEATURES
            if feature not in df.columns
        ]

        if missing_features:

            raise ValueError(
                "Final dataset is missing behavioral "
                "features: "
                + ", ".join(
                    missing_features
                )
            )

        duplicate_keys = int(
            df.duplicated(
                MERGE_KEYS
            ).sum()
        )

        print()

        print(
            "Duplicate transaction keys:",
            duplicate_keys,
        )

        if duplicate_keys > 0:

            raise ValueError(
                "Final dataset still contains duplicate "
                "transaction keys."
            )

        null_counts = (
            df[BEHAVIORAL_FEATURES]
            .isna()
            .sum()
        )

        total_nulls = int(
            null_counts.sum()
        )

        print(
            "Behavioral feature null values:",
            total_nulls,
        )

        if total_nulls > 0:

            print(
                null_counts[
                    null_counts > 0
                ]
                .to_string()
            )

            raise ValueError(
                "Final dataset contains missing behavioral "
                "feature values."
            )

        print()

        print(
            "Final dataset verification PASSED."
        )

        print("=" * 70)


def main():

    print()

    print("=" * 70)

    print(
        "BEHAVIORAL FEATURE MERGE"
    )

    print("=" * 70)

    print()

    BehavioralFeatureMerger.process_file(
        TRAIN_BASE_FILE,
        TRAIN_BEHAVIORAL_FILE,
        TRAIN_OUTPUT,
    )

    BehavioralFeatureMerger.process_file(
        TEST_BASE_FILE,
        TEST_BEHAVIORAL_FILE,
        TEST_OUTPUT,
    )

    print()

    BehavioralFeatureMerger.verify_output(
        TRAIN_OUTPUT
    )

    print()

    BehavioralFeatureMerger.verify_output(
        TEST_OUTPUT
    )

    print()

    print("=" * 70)

    print(
        "BEHAVIORAL FEATURE MERGE COMPLETED SUCCESSFULLY"
    )

    print("=" * 70)

    print()

    print(
        "Training Final File:",
        TRAIN_OUTPUT,
    )

    print(
        "Testing Final File :",
        TEST_OUTPUT,
    )

    print()

    print(
        "Behavioral Features:"
    )

    for index, feature in enumerate(
        BEHAVIORAL_FEATURES,
        start=1,
    ):

        print(
            f"{index:02d}. {feature}"
        )

    print()


if __name__ == "__main__":
    main()
