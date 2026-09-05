from pathlib import Path

import joblib
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "models"

TRAIN_FILE = DATASET_DIR / "fraudTrain.csv"
TEST_FILE = DATASET_DIR / "fraudTest.csv"

TRAIN_OUTPUT = MODEL_DIR / "train_behavioral_features.pkl"
TEST_OUTPUT = MODEL_DIR / "test_behavioral_features.pkl"


TRANSACTION_KEYS = [
    "cc_num",
    "transaction_time",
    "trans_num",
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


class BehavioralDatasetBuilder:

    @staticmethod
    def validate_dataset(df: pd.DataFrame):

        required_columns = [
            "cc_num",
            "merchant",
            "city",
            "state",
            "lat",
            "long",
            "trans_date_trans_time",
            "trans_num",
        ]

        if "amount" not in df.columns and "amt" not in df.columns:
            required_columns.append("amount")

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                "Required columns are missing: "
                + ", ".join(missing_columns)
            )

    @staticmethod
    def prepare_dataframe(
        df: pd.DataFrame
    ) -> pd.DataFrame:

        print("Preparing behavioral dataset...")

        df = df.copy()

        if (
            "amt" in df.columns
            and "amount" not in df.columns
        ):
            df = df.rename(
                columns={
                    "amt": "amount"
                }
            )

        BehavioralDatasetBuilder.validate_dataset(df)

        df = df.reset_index(
            drop=True
        )

        df["transaction_time"] = pd.to_datetime(
            df["trans_date_trans_time"],
            errors="coerce"
        )

        if df["transaction_time"].isna().any():

            invalid_count = int(
                df["transaction_time"].isna().sum()
            )

            raise ValueError(
                "Invalid transaction timestamps found: "
                f"{invalid_count}"
            )

        df["cc_num"] = (
            df["cc_num"]
            .astype(str)
            .str.strip()
        )

        df["trans_num"] = (
            df["trans_num"]
            .astype(str)
            .str.strip()
        )

        df["merchant"] = (
            df["merchant"]
            .astype(str)
        )

        df["city"] = (
            df["city"]
            .astype(str)
        )

        df["state"] = (
            df["state"]
            .astype(str)
        )

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        df["lat"] = pd.to_numeric(
            df["lat"],
            errors="coerce"
        )

        df["long"] = pd.to_numeric(
            df["long"],
            errors="coerce"
        )

        if df["amount"].isna().any():
            raise ValueError(
                "Invalid amount values found."
            )

        if df["lat"].isna().any():
            raise ValueError(
                "Invalid latitude values found."
            )

        if df["long"].isna().any():
            raise ValueError(
                "Invalid longitude values found."
            )

        duplicate_mask = df.duplicated(
            subset=TRANSACTION_KEYS,
            keep=False
        )

        if duplicate_mask.any():

            duplicate_rows = int(
                duplicate_mask.sum()
            )

            raise ValueError(
                "Duplicate transaction keys found: "
                f"{duplicate_rows}"
            )

        return df

    @staticmethod
    def transaction_frequency(
        df: pd.DataFrame
    ) -> pd.DataFrame:

        result = pd.DataFrame(
            index=df.index
        )

        frequency_1h = np.zeros(
            len(df),
            dtype=np.int32
        )

        frequency_24h = np.zeros(
            len(df),
            dtype=np.int32
        )

        one_hour_ns = pd.Timedelta(
            hours=1
        ).value

        one_day_ns = pd.Timedelta(
            hours=24
        ).value

        for _, group in df.groupby(
            "cc_num",
            sort=False
        ):

            positions = group.index.to_numpy()

            times = (
                group["transaction_time"]
                .astype("int64")
                .to_numpy()
            )

            left_1h = 0
            left_24h = 0

            for right in range(
                len(times)
            ):

                while (
                    left_1h < right
                    and (
                        times[right]
                        - times[left_1h]
                    ) >= one_hour_ns
                ):
                    left_1h += 1

                while (
                    left_24h < right
                    and (
                        times[right]
                        - times[left_24h]
                    ) >= one_day_ns
                ):
                    left_24h += 1

                frequency_1h[
                    positions[right]
                ] = right - left_1h

                frequency_24h[
                    positions[right]
                ] = right - left_24h

        result[
            "transaction_frequency_1h"
        ] = frequency_1h

        result[
            "transaction_frequency_24h"
        ] = frequency_24h

        return result

    @staticmethod
    def amount_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:

        result = pd.DataFrame(
            index=df.index
        )

        previous_sum = (
            df.groupby(
                "cc_num"
            )["amount"]
            .cumsum()
            - df["amount"]
        )

        previous_count = (
            df.groupby(
                "cc_num"
            )
            .cumcount()
        )

        average_amount = (
            previous_sum
            / previous_count.replace(
                0,
                np.nan
            )
        )

        average_amount = (
            average_amount
            .fillna(0.0)
        )

        result[
            "average_transaction_amount"
        ] = average_amount

        result[
            "amount_deviation"
        ] = np.where(
            average_amount > 0,
            (
                df["amount"]
                - average_amount
            )
            / average_amount,
            0.0
        )

        return result

    @staticmethod
    def distance_from_usual_location(
        df: pd.DataFrame
    ) -> pd.Series:

        usual_lat = (
            df.groupby(
                "cc_num"
            )["lat"]
            .transform("first")
        )

        usual_long = (
            df.groupby(
                "cc_num"
            )["long"]
            .transform("first")
        )

        lat1 = np.radians(
            usual_lat
        )

        lon1 = np.radians(
            usual_long
        )

        lat2 = np.radians(
            df["lat"]
        )

        lon2 = np.radians(
            df["long"]
        )

        delta_lat = (
            lat2 - lat1
        )

        delta_lon = (
            lon2 - lon1
        )

        a = (
            np.sin(
                delta_lat / 2
            ) ** 2
            +
            np.cos(lat1)
            * np.cos(lat2)
            * np.sin(
                delta_lon / 2
            ) ** 2
        )

        a = np.clip(
            a,
            0,
            1
        )

        c = (
            2
            * np.arcsin(
                np.sqrt(a)
            )
        )

        earth_radius_km = 6371.0088

        distance = (
            earth_radius_km * c
        )

        return pd.Series(
            distance,
            index=df.index
        ).fillna(0.0)

    @staticmethod
    def new_merchant(
        df: pd.DataFrame
    ) -> pd.Series:

        previous_count = (
            df.groupby(
                [
                    "cc_num",
                    "merchant"
                ]
            )
            .cumcount()
        )

        return (
            previous_count == 0
        ).astype(int)

    @staticmethod
    def new_city(
        df: pd.DataFrame
    ) -> pd.Series:

        previous_count = (
            df.groupby(
                [
                    "cc_num",
                    "city"
                ]
            )
            .cumcount()
        )

        return (
            previous_count == 0
        ).astype(int)

    @staticmethod
    def new_device(
        df: pd.DataFrame
    ) -> pd.Series:

        if (
            "device_identifier"
            not in df.columns
        ):

            return pd.Series(
                1,
                index=df.index,
                dtype=int
            )

        device = (
            df["device_identifier"]
            .fillna(
                "__MISSING_DEVICE__"
            )
            .astype(str)
        )

        temp = df.copy()

        temp["device_identifier"] = device

        previous_count = (
            temp.groupby(
                [
                    "cc_num",
                    "device_identifier"
                ]
            )
            .cumcount()
        )

        return (
            previous_count == 0
        ).astype(int)

    @staticmethod
    def time_since_previous_transaction(
        df: pd.DataFrame
    ) -> pd.Series:

        previous_time = (
            df.groupby(
                "cc_num"
            )["transaction_time"]
            .shift(1)
        )

        seconds = (
            df["transaction_time"]
            - previous_time
        ).dt.total_seconds()

        return seconds.fillna(0.0)

    @staticmethod
    def build(
        df: pd.DataFrame
    ) -> pd.DataFrame:

        df = (
            BehavioralDatasetBuilder
            .prepare_dataframe(df)
        )

        print(
            "Sorting transactions..."
        )

        df = df.sort_values(
            [
                "cc_num",
                "transaction_time",
                "trans_num",
            ],
            kind="mergesort"
        ).reset_index(
            drop=True
        )

        print(
            "Calculating transaction frequency..."
        )

        frequency = (
            BehavioralDatasetBuilder
            .transaction_frequency(df)
        )

        print(
            "Calculating amount features..."
        )

        amount_features = (
            BehavioralDatasetBuilder
            .amount_features(df)
        )

        print(
            "Calculating distance features..."
        )

        distance = (
            BehavioralDatasetBuilder
            .distance_from_usual_location(df)
        )

        print(
            "Calculating merchant features..."
        )

        new_merchant = (
            BehavioralDatasetBuilder
            .new_merchant(df)
        )

        print(
            "Calculating city features..."
        )

        new_city = (
            BehavioralDatasetBuilder
            .new_city(df)
        )

        print(
            "Calculating device features..."
        )

        new_device = (
            BehavioralDatasetBuilder
            .new_device(df)
        )

        print(
            "Calculating transaction time features..."
        )

        time_since_previous = (
            BehavioralDatasetBuilder
            .time_since_previous_transaction(df)
        )

        result = pd.DataFrame(
            {
                "cc_num":
                    df["cc_num"].to_numpy(),

                "transaction_time":
                    df[
                        "transaction_time"
                    ].to_numpy(),

                "trans_num":
                    df["trans_num"].to_numpy(),

                "transaction_frequency_1h":
                    frequency[
                        "transaction_frequency_1h"
                    ].to_numpy(),

                "transaction_frequency_24h":
                    frequency[
                        "transaction_frequency_24h"
                    ].to_numpy(),

                "average_transaction_amount":
                    amount_features[
                        "average_transaction_amount"
                    ].to_numpy(),

                "amount_deviation":
                    amount_features[
                        "amount_deviation"
                    ].to_numpy(),

                "distance_from_usual_location":
                    distance.to_numpy(),

                "new_merchant_indicator":
                    new_merchant.to_numpy(),

                "new_city_indicator":
                    new_city.to_numpy(),

                "new_device_indicator":
                    new_device.to_numpy(),

                "time_since_previous_transaction":
                    time_since_previous.to_numpy(),
            }
        )

        result = result.reset_index(
            drop=True
        )

        if result[
            TRANSACTION_KEYS
        ].duplicated().any():

            raise ValueError(
                "Behavioral output contains duplicate "
                "transaction keys."
            )

        if result[
            BEHAVIORAL_FEATURES
        ].isna().any().any():

            raise ValueError(
                "Behavioral features contain null values."
            )

        print(
            "Behavioral Feature Count:",
            len(BEHAVIORAL_FEATURES)
        )

        print(
            "Behavioral Dataset Shape:",
            result.shape
        )

        return result

    @staticmethod
    def process_file(
        input_file: Path,
        output_file: Path
    ):

        print()
        print(
            "=" * 70
        )

        print(
            f"Processing: {input_file.name}"
        )

        print(
            "=" * 70
        )

        if not input_file.exists():

            raise FileNotFoundError(
                f"Dataset not found: {input_file}"
            )

        df = pd.read_csv(
            input_file
        )

        print(
            "Original Shape:",
            df.shape
        )

        behavioral = (
            BehavioralDatasetBuilder
            .build(df)
        )

        output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        joblib.dump(
            behavioral,
            output_file
        )

        print(
            "Saved:",
            output_file
        )

        print()


def main():

    BehavioralDatasetBuilder.process_file(
        TRAIN_FILE,
        TRAIN_OUTPUT
    )

    BehavioralDatasetBuilder.process_file(
        TEST_FILE,
        TEST_OUTPUT
    )

    print(
        "=" * 70
    )

    print(
        "BEHAVIORAL DATASET BUILD COMPLETED"
    )

    print(
        "=" * 70
    )

    print()

    print(
        "Training Behavioral File:",
        TRAIN_OUTPUT
    )

    print(
        "Testing Behavioral File :",
        TEST_OUTPUT
    )

    print()

    print(
        "Transaction Keys:"
    )

    for index, key in enumerate(
        TRANSACTION_KEYS,
        start=1
    ):

        print(
            f"{index:02d}. {key}"
        )

    print()

    print(
        "Behavioral Features:"
    )

    for index, feature in enumerate(
        BEHAVIORAL_FEATURES,
        start=1
    ):

        print(
            f"{index:02d}. {feature}"
        )


if __name__ == "__main__":
    main()