from __future__ import annotations

from sqlalchemy import text

from backend.app.database.connection import engine
from ml.prediction.predict_single import predict_transaction


USER_ID = 23
CARD_NUMBER = "9999999999999999"

TRANSACTION_1_TIME = "2026-08-22 10:00:00"
TRANSACTION_2_TIME = "2026-08-22 10:30:00"


def get_transaction_count() -> int:

    query = text(
        """
        SELECT COUNT(*) AS transaction_count
        FROM transactions
        WHERE user_id = :user_id
          AND cc_num = :cc_num
        """
    )

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {
                "user_id": USER_ID,
                "cc_num": CARD_NUMBER,
            },
        )

        row = result.fetchone()

    return int(row[0])


def print_result(
    number: int,
    result: dict,
):

    print()
    print("=" * 70)
    print(
        f"TRANSACTION {number} RESULT"
    )
    print("=" * 70)

    print()

    print(
        "User ID                 :",
        result.get("user_id"),
    )

    print(
        "Card Number             :",
        result.get("cc_num"),
    )

    print(
        "Previous History Count  :",
        result.get("history_count"),
    )

    print(
        "History Available       :",
        result.get("history_available"),
    )

    print(
        "Fraud Probability       :",
        result.get("fraud_probability"),
    )

    print(
        "River Anomaly Score     :",
        result.get("anomaly_score"),
    )

    print(
        "River Anomaly            :",
        result.get("is_anomaly"),
    )

    print(
        "River Model Updated      :",
        result.get(
            "river_model_updated"
        ),
    )

    print(
        "Transaction Saved        :",
        result.get(
            "transaction_saved"
        ),
    )

    print(
        "Risk Score               :",
        result.get("risk_score"),
    )

    print(
        "Final Fraud Decision     :",
        result.get("is_fraud"),
    )


def process_transaction_1() -> dict:

    print()
    print("=" * 70)
    print("PROCESSING TRANSACTION 1")
    print("=" * 70)

    print()

    print(
        "Time     :",
        TRANSACTION_1_TIME,
    )

    print(
        "Merchant : Amazon",
    )

    print(
        "Amount   : 500.00",
    )

    result = predict_transaction(

        user_id=USER_ID,

        cc_num=CARD_NUMBER,

        transaction_time=(
            TRANSACTION_1_TIME
        ),

        merchant="Amazon",

        category="electronics",

        amount=500.0,

        city="Hyderabad",

        state="Telangana",

        zip=500001,

        lat=17.3850,

        long=78.4867,

        gender="Male",

        job="Software Engineer",

        city_pop=6809970,

        customer_age=22,

        device_identifier=(
            "TEST-DEVICE-001"
        ),

        device_type="mobile",

        transaction_source="web",
    )

    return result


def process_transaction_2() -> dict:

    print()
    print("=" * 70)
    print("PROCESSING TRANSACTION 2")
    print("=" * 70)

    print()

    print(
        "Time     :",
        TRANSACTION_2_TIME,
    )

    print(
        "Merchant : Flipkart",
    )

    print(
        "Amount   : 5000.00",
    )

    result = predict_transaction(

        user_id=USER_ID,

        cc_num=CARD_NUMBER,

        transaction_time=(
            TRANSACTION_2_TIME
        ),

        merchant="Flipkart",

        category="electronics",

        amount=5000.0,

        city="Hyderabad",

        state="Telangana",

        zip=500001,

        lat=17.3850,

        long=78.4867,

        gender="Male",

        job="Software Engineer",

        city_pop=6809970,

        customer_age=22,

        device_identifier=(
            "TEST-DEVICE-001"
        ),

        device_type="mobile",

        transaction_source="web",
    )

    return result


def main():

    print()
    print("=" * 70)
    print(
        "RIVER ONLINE LEARNING VERIFICATION"
    )
    print("=" * 70)

    print()

    print(
        "Test User ID            :",
        USER_ID,
    )

    print(
        "Test Card Number        :",
        CARD_NUMBER,
    )

    print()

    print(
        "Checking initial SQL history..."
    )

    initial_count = (
        get_transaction_count()
    )

    print()

    print(
        "Initial Transaction Count :",
        initial_count,
    )

    if initial_count != 0:

        print()
        print("=" * 70)
        print("TEST STOPPED")
        print("=" * 70)

        print()

        print(
            "This user + card combination "
            "is not clean."
        )

        print(
            "Expected history count: 0"
        )

        print(
            "Actual history count  :",
            initial_count,
        )

        print()

        print(
            "Use another existing user "
            "with an unused card number."
        )

        return

    print()
    print(
        "Initial history verified: 0"
    )

    transaction_1 = (
        process_transaction_1()
    )

    print_result(
        number=1,
        result=transaction_1,
    )

    count_after_transaction_1 = (
        get_transaction_count()
    )

    print()
    print(
        "=" * 70
    )

    print(
        "DATABASE CHECK AFTER TRANSACTION 1"
    )

    print(
        "=" * 70
    )

    print()

    print(
        "Transaction Count :",
        count_after_transaction_1,
    )

    transaction_2 = (
        process_transaction_2()
    )

    print_result(
        number=2,
        result=transaction_2,
    )

    count_after_transaction_2 = (
        get_transaction_count()
    )

    print()
    print("=" * 70)
    print(
        "FINAL DATABASE CHECK"
    )
    print("=" * 70)

    print()

    print(
        "Initial Count              :",
        initial_count,
    )

    print(
        "After Transaction 1        :",
        count_after_transaction_1,
    )

    print(
        "After Transaction 2        :",
        count_after_transaction_2,
    )

    print()
    print("=" * 70)
    print(
        "ONLINE LEARNING VERIFICATION"
    )
    print("=" * 70)

    print()

    test_passed = True

    if initial_count != 0:

        print(
            "[FAIL] Initial history is not zero."
        )

        test_passed = False

    else:

        print(
            "[PASS] Initial history count = 0."
        )

    if count_after_transaction_1 != 1:

        print(
            "[FAIL] Transaction 1 was not "
            "saved as expected."
        )

        test_passed = False

    else:

        print(
            "[PASS] Transaction 1 saved."
        )

    if count_after_transaction_2 != 2:

        print(
            "[FAIL] Transaction 2 was not "
            "saved as expected."
        )

        test_passed = False

    else:

        print(
            "[PASS] Transaction 2 saved."
        )

    history_1 = int(
        transaction_1.get(
            "history_count",
            -1,
        )
    )

    history_2 = int(
        transaction_2.get(
            "history_count",
            -1,
        )
    )

    print()

    print(
        "Transaction 1 Previous History :",
        history_1,
    )

    print(
        "Transaction 2 Previous History :",
        history_2,
    )

    print()

    if history_1 == 0:

        print(
            "[PASS] Transaction 1 started "
            "with no previous history."
        )

    else:

        print(
            "[FAIL] Transaction 1 did not "
            "start with zero history."
        )

        test_passed = False

    if history_2 == 1:

        print(
            "[PASS] Transaction 2 saw "
            "Transaction 1 as previous history."
        )

    else:

        print(
            "[FAIL] Transaction 2 did not "
            "see exactly one previous transaction."
        )

        test_passed = False

    river_updated_1 = bool(
        transaction_1.get(
            "river_model_updated",
            False,
        )
    )

    river_updated_2 = bool(
        transaction_2.get(
            "river_model_updated",
            False,
        )
    )

    print()

    print(
        "Transaction 1 River Updated :",
        river_updated_1,
    )

    print(
        "Transaction 2 River Updated :",
        river_updated_2,
    )

    if river_updated_2:

        print(
            "[PASS] River model updated "
            "after Transaction 2."
        )

    else:

        print(
            "[FAIL] River model was not "
            "updated after Transaction 2."
        )

        test_passed = False

    print()
    print("=" * 70)

    if test_passed:

        print(
            "FINAL RESULT: PASS"
        )

        print()

        print(
            "River online/incremental learning "
            "workflow verified successfully."
        )

        print()

        print(
            "Verified flow:"
        )

        print(
            "Transaction 1"
        )

        print(
            "    ↓"
        )

        print(
            "SQL history = 0"
        )

        print(
            "    ↓"
        )

        print(
            "Transaction saved"
        )

        print(
            "    ↓"
        )

        print(
            "Transaction 2"
        )

        print(
            "    ↓"
        )

        print(
            "SQL history = 1"
        )

        print(
            "    ↓"
        )

        print(
            "River uses Transaction 1 "
            "as previous behavioral history"
        )

        print(
            "    ↓"
        )

        print(
            "River score_one()"
        )

        print(
            "    ↓"
        )

        print(
            "River decision"
        )

        print(
            "    ↓"
        )

        print(
            "River learn_one()"
        )

        print(
            "    ↓"
        )

        print(
            "Updated River model saved"
        )

    else:

        print(
            "FINAL RESULT: FAIL"
        )

        print()

        print(
            "Review the failed checks above."
        )

    print(
        "=" * 70
    )


if __name__ == "__main__":
    main()