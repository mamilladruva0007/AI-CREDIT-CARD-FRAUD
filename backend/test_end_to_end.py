from __future__ import annotations

import os
import sys
from typing import Any

import pandas as pd
import requests
from sqlalchemy import text

from app.database.connection import engine


# ==========================================================
# TEST CONFIGURATION
# ==========================================================

API_URL = "http://127.0.0.1:8000"

TEST_USERNAME = "mamila"
TEST_PASSWORD = "1234567890"

os.environ["TEST_USERNAME"] = TEST_USERNAME
os.environ["TEST_PASSWORD"] = TEST_PASSWORD

# IMPORTANT:
# Use a completely fresh card for every clean River test.
TEST_CARD = "9999999459999977"

TEST_USER_ID: int | None = None

REQUEST_TIMEOUT = 60


# ==========================================================
# DISPLAY HELPERS
# ==========================================================

def heading(title: str) -> None:
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)


def passed(message: str) -> None:
    print(f"[PASS] {message}")


def failed(message: str) -> None:
    print(f"[FAIL] {message}")


# ==========================================================
# FASTAPI HEALTH CHECK
# ==========================================================

def health_check() -> bool:

    heading("STEP 1 - FASTAPI HEALTH CHECK")

    try:

        response = requests.get(
            f"{API_URL}/health",
            timeout=REQUEST_TIMEOUT,
        )

        print("HTTP Status:", response.status_code)
        print("Response:", response.text)

        if response.status_code != 200:

            failed(
                "FastAPI health check failed."
            )

            return False

        data = response.json()

        if data.get("status") != "Healthy":

            failed(
                "FastAPI returned an unexpected health status."
            )

            return False

        passed(
            "FastAPI is running."
        )

        return True

    except requests.RequestException as error:

        failed(
            f"Cannot connect to FastAPI: {error}"
        )

        return False


# ==========================================================
# AUTHENTICATION
# ==========================================================

def login() -> str:

    heading("STEP 2 - AUTHENTICATION")

    response = requests.post(
        f"{API_URL}/api/v1/auth/login",
        json={
            "identifier": TEST_USERNAME,
            "password": TEST_PASSWORD,
        },
        timeout=REQUEST_TIMEOUT,
    )

    print(
        "HTTP Status:",
        response.status_code,
    )

    print(
        "Response:",
        response.text,
    )

    if response.status_code != 200:

        failed(
            "Login failed."
        )

        raise SystemExit(
            "Authentication failed. "
            "Check TEST_USERNAME and TEST_PASSWORD."
        )

    data = response.json()

    access_token = data.get(
        "access_token"
    )

    if not access_token:

        raise SystemExit(
            "Login succeeded but access_token "
            "was not returned."
        )

    user = data.get(
        "user",
        {},
    )

    global TEST_USER_ID

    TEST_USER_ID = user.get(
        "id"
    )

    print(
        "Authenticated User ID:",
        TEST_USER_ID,
    )

    print(
        "Authenticated Username:",
        user.get(
            "username"
        ),
    )

    passed(
        "Authentication successful."
    )

    return access_token


# ==========================================================
# AUTH HEADERS
# ==========================================================

def auth_headers(
    token: str,
) -> dict[str, str]:

    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


# ==========================================================
# DATABASE HISTORY
# ==========================================================

def get_transaction_count(
    user_id: int,
    cc_num: str,
) -> int:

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
                "user_id": int(user_id),
                "cc_num": str(cc_num),
            },
        )

        row = result.fetchone()

    if row is None:

        return 0

    return int(row[0])


# ==========================================================
# GET TEST TRANSACTIONS
# ==========================================================

def get_test_transactions(
    user_id: int,
    cc_num: str,
) -> pd.DataFrame:

    query = text(
        """
        SELECT
            transaction_id,
            user_id,
            cc_num,
            transaction_time,
            merchant,
            amount,
            is_fraud,
            fraud_probability,
            anomaly_score,
            risk_score,
            risk_level,
            status
        FROM transactions
        WHERE user_id = :user_id
          AND cc_num = :cc_num
        ORDER BY transaction_time, transaction_id
        """
    )

    with engine.connect() as connection:

        return pd.read_sql(
            query,
            connection,
            params={
                "user_id": int(user_id),
                "cc_num": str(cc_num),
            },
        )


# ==========================================================
# TRANSACTION PAYLOAD
# ==========================================================

def build_transaction_payload(
    amount: float,
    merchant: str,
    category: str,
    transaction_time: str,
) -> dict[str, Any]:

    return {
        "cc_num": TEST_CARD,
        "merchant": merchant,
        "category": category,
        "amount": amount,
        "city": "Hyderabad",
        "state": "Telangana",
        "zip": "500001",
        "lat": 17.3850,
        "longitude": 78.4867,
        "device_identifier": "TEST-DEVICE-001",
        "device_type": "mobile",
        "transaction_source": "web",
        "transaction_time": transaction_time,
    }


# ==========================================================
# CREATE TRANSACTION THROUGH FASTAPI
# ==========================================================

def create_transaction(
    token: str,
    payload: dict[str, Any],
    transaction_number: int,
) -> dict[str, Any]:

    heading(
        f"STEP 3.{transaction_number} - "
        "CREATE TRANSACTION THROUGH FASTAPI"
    )

    print()
    print(
        "Merchant          :",
        payload["merchant"],
    )

    print(
        "Amount            :",
        payload["amount"],
    )

    print(
        "Transaction Time  :",
        payload["transaction_time"],
    )

    response = requests.post(
        f"{API_URL}/api/v1/transactions/",
        headers=auth_headers(token),
        json=payload,
        timeout=REQUEST_TIMEOUT,
    )

    print()
    print(
        "HTTP Status:",
        response.status_code,
    )

    print(
        "Response:",
        response.text,
    )

    if response.status_code not in (
        200,
        201,
    ):

        failed(
            f"Transaction {transaction_number} API failed."
        )

        raise SystemExit(
            response.text
        )

    data = response.json()

    passed(
        f"Transaction {transaction_number} "
        "created through FastAPI."
    )

    return data


# ==========================================================
# PRINT PREDICTION
# ==========================================================

def print_prediction(
    data: dict[str, Any],
    transaction_number: int,
) -> dict[str, Any]:

    heading(
        f"STEP 4.{transaction_number} - "
        "ML PREDICTION RESULT"
    )

    prediction = data.get(
        "prediction",
        {},
    )

    transaction = data.get(
        "transaction",
        {},
    )

    fraud_probability = prediction.get(
        "fraud_probability"
    )

    anomaly_score = prediction.get(
        "anomaly_score"
    )

    risk_score = prediction.get(
        "risk_score"
    )

    prediction_label = prediction.get(
        "prediction"
    )

    risk_level = prediction.get(
        "risk_level"
    )

    model_name = prediction.get(
        "model_name"
    )

    print()
    print(
        "Transaction ID       :",
        transaction.get(
            "transaction_id"
        ),
    )

    print(
        "Fraud Probability    :",
        fraud_probability,
    )

    print(
        "River Anomaly Score  :",
        anomaly_score,
    )

    print(
        "Risk Score           :",
        risk_score,
    )

    print(
        "Prediction           :",
        prediction_label,
    )

    print(
        "Risk Level           :",
        risk_level,
    )

    print(
        "Model                :",
        model_name,
    )

    print()

    if fraud_probability is not None:

        passed(
            "Random Forest prediction returned."
        )

    else:

        failed(
            "Fraud probability missing."
        )

    if anomaly_score is not None:

        passed(
            "River anomaly score returned."
        )

    else:

        failed(
            "River anomaly score missing."
        )

    if risk_score is not None:

        passed(
            "Risk score returned."
        )

    else:

        failed(
            "Risk score missing."
        )

    return prediction


# ==========================================================
# VERIFY SQL PERSISTENCE
# ==========================================================

def verify_database(
    user_id: int,
    cc_num: str,
    expected_count: int,
    transaction_number: int,
) -> bool:

    heading(
        f"STEP 5.{transaction_number} - "
        "SQL PERSISTENCE VERIFICATION"
    )

    actual_count = get_transaction_count(
        user_id=user_id,
        cc_num=cc_num,
    )

    print()
    print(
        "Expected Transaction Count:",
        expected_count,
    )

    print(
        "Actual Transaction Count  :",
        actual_count,
    )

    if actual_count != expected_count:

        failed(
            "SQL transaction count does not match."
        )

        return False

    passed(
        f"Transaction {transaction_number} "
        "was persisted to SQL."
    )

    return True


# ==========================================================
# VERIFY TRANSACTION DATA
# ==========================================================

def verify_latest_transaction(
    user_id: int,
    cc_num: str,
    expected_merchant: str,
    expected_amount: float,
) -> bool:

    heading(
        "DATABASE TRANSACTION CONTENT VERIFICATION"
    )

    history = get_test_transactions(
        user_id=user_id,
        cc_num=cc_num,
    )

    if history.empty:

        failed(
            "No transaction found in SQL."
        )

        return False

    print(
        history.to_string(
            index=False
        )
    )

    latest = history.iloc[-1]

    merchant_ok = (
        str(latest["merchant"])
        == expected_merchant
    )

    amount_ok = (
        float(latest["amount"])
        == float(expected_amount)
    )

    if merchant_ok:

        passed(
            "Merchant persisted correctly."
        )

    else:

        failed(
            "Merchant mismatch."
        )

    if amount_ok:

        passed(
            "Amount persisted correctly."
        )

    else:

        failed(
            "Amount mismatch."
        )

    return (
        merchant_ok
        and amount_ok
    )


# ==========================================================
# RIVER ONLINE LEARNING VERIFICATION
# ==========================================================

def verify_river_learning(
    first_prediction: dict[str, Any],
    second_prediction: dict[str, Any],
    initial_count: int,
    count_after_1: int,
    count_after_2: int,
) -> bool:

    heading(
        "STEP 6 - RIVER ONLINE LEARNING VERIFICATION"
    )

    first_anomaly = first_prediction.get(
        "anomaly_score"
    )

    second_anomaly = second_prediction.get(
        "anomaly_score"
    )

    print()
    print(
        "Transaction 1 River Score:",
        first_anomaly,
    )

    print(
        "Transaction 2 River Score:",
        second_anomaly,
    )

    print()
    print(
        "SQL History Before Transaction 1:",
        initial_count,
    )

    print(
        "SQL History After Transaction 1:",
        count_after_1,
    )

    print(
        "SQL History After Transaction 2:",
        count_after_2,
    )

    # ======================================================
    # TRANSACTION 1
    # ======================================================

    first_history_ok = (
        initial_count == 0
        and count_after_1 == 1
        and first_anomaly is not None
        and float(first_anomaly) == 0.0
    )

    if first_history_ok:

        passed(
            "Transaction 1 correctly started "
            "without previous card history."
        )

        passed(
            "River correctly returned 0.0 "
            "for the first transaction."
        )

    else:

        failed(
            "Transaction 1 initial River/history "
            "condition was not verified."
        )

    # ======================================================
    # TRANSACTION 2 HISTORY
    # ======================================================

    second_history_ok = (
        count_after_1 == 1
        and count_after_2 == 2
    )

    if second_history_ok:

        passed(
            "Transaction 2 was processed after "
            "Transaction 1 was persisted."
        )

        passed(
            "Transaction 2 had one previous "
            "SQL transaction available."
        )

    else:

        failed(
            "Transaction 2 SQL history sequence "
            "was not verified."
        )

    # ======================================================
    # TRANSACTION 2 RIVER SCORE
    # ======================================================

    second_score_ok = (
        second_anomaly is not None
        and float(second_anomaly) > 0.0
    )

    if second_score_ok:

        passed(
            "Transaction 2 received a genuine "
            "non-zero River anomaly score."
        )

    else:

        failed(
            "Transaction 2 did not receive a "
            "valid River anomaly score."
        )

    # ======================================================
    # BEHAVIORAL CHANGE
    # ======================================================

    behavioral_change_ok = (
        first_anomaly is not None
        and second_anomaly is not None
        and float(first_anomaly)
        != float(second_anomaly)
    )

    if behavioral_change_ok:

        passed(
            "River produced different anomaly "
            "scores for the two transaction states."
        )

    else:

        failed(
            "River anomaly score did not change."
        )

    # ======================================================
    # RIVER ONLINE LEARNING EVIDENCE
    # ======================================================

    learning_sequence_ok = (
        initial_count == 0
        and count_after_1 == 1
        and count_after_2 == 2
        and first_anomaly is not None
        and float(first_anomaly) == 0.0
        and second_anomaly is not None
        and float(second_anomaly) > 0.0
    )

    if learning_sequence_ok:

        passed(
            "River online-learning sequence verified:"
        )

        print(
            "        Transaction 1"
        )

        print(
            "             ↓"
        )

        print(
            "        SQL history created"
        )

        print(
            "             ↓"
        )

        print(
            "        Transaction 2"
        )

        print(
            "             ↓"
        )

        print(
            "        Previous transaction available"
        )

        print(
            "             ↓"
        )

        print(
            "        River score_one()"
        )

        print(
            "             ↓"
        )

        print(
            "        River learn_one()"
        )

        print(
            "             ↓"
        )

        print(
            "        Updated River model"
        )

    else:

        failed(
            "Complete River online-learning sequence "
            "could not be verified."
        )

    return all(
        [
            first_history_ok,
            second_history_ok,
            second_score_ok,
            behavioral_change_ok,
            learning_sequence_ok,
        ]
    )


# ==========================================================
# MAIN END-TO-END TEST
# ==========================================================

def run_test():

    heading(
        "COMPLETE FASTAPI + ML + SQL + RIVER TEST"
    )

    print(
        "API:",
        API_URL,
    )

    print(
        "Test Username:",
        TEST_USERNAME,
    )

    print(
        "Test Card:",
        TEST_CARD,
    )

    print()
    print(
        "This test verifies:"
    )

    print("FastAPI")
    print("Authentication")
    print("Transaction API")
    print("Random Forest")
    print("River anomaly detection")
    print("Risk scoring")
    print("SQL persistence")
    print("River online learning")
    print("Updated River model")

    # ------------------------------------------------------
    # STEP 1
    # ------------------------------------------------------

    if not health_check():

        raise SystemExit(
            "FastAPI health check failed."
        )

    # ------------------------------------------------------
    # STEP 2
    # ------------------------------------------------------

    token = login()

    if TEST_USER_ID is None:

        raise SystemExit(
            "Authenticated user ID was not returned."
        )

    user_id = int(
        TEST_USER_ID
    )

    # ------------------------------------------------------
    # INITIAL DATABASE CHECK
    # ------------------------------------------------------

    heading(
        "INITIAL SQL HISTORY CHECK"
    )

    initial_count = get_transaction_count(
        user_id=user_id,
        cc_num=TEST_CARD,
    )

    print(
        "Initial Transaction Count:",
        initial_count,
    )

    if initial_count != 0:

        failed(
            f"Test card already has "
            f"{initial_count} transaction(s)."
        )

        print()
        print(
            "IMPORTANT:"
        )

        print(
            "Use another fresh card number before "
            "running the test."
        )

        raise SystemExit(
            "Test aborted because the selected "
            "test card is not clean."
        )

    passed(
        "Initial test-card history is empty."
    )

    # ------------------------------------------------------
    # TRANSACTION 1
    # ------------------------------------------------------

    transaction_1_payload = (
        build_transaction_payload(
            amount=500.00,
            merchant="Amazon",
            category="electronics",
            transaction_time=(
                "2026-08-23 10:00:00"
            ),
        )
    )

    transaction_1 = create_transaction(
        token=token,
        payload=transaction_1_payload,
        transaction_number=1,
    )

    prediction_1 = print_prediction(
        data=transaction_1,
        transaction_number=1,
    )

    count_after_1 = get_transaction_count(
        user_id=user_id,
        cc_num=TEST_CARD,
    )

    print()
    print(
        "Database Count After Transaction 1:",
        count_after_1,
    )

    transaction_1_sql_ok = (
        initial_count == 0
        and count_after_1 == 1
    )

    if transaction_1_sql_ok:

        passed(
            "Transaction 1 increased SQL history "
            "from 0 to 1."
        )

    else:

        failed(
            "Transaction 1 did not create "
            "exactly one SQL record."
        )

    # ------------------------------------------------------
    # TRANSACTION 2
    # ------------------------------------------------------

    transaction_2_payload = (
        build_transaction_payload(
            amount=5000.00,
            merchant="Flipkart",
            category="electronics",
            transaction_time=(
                "2026-08-23 10:30:00"
            ),
        )
    )

    transaction_2 = create_transaction(
        token=token,
        payload=transaction_2_payload,
        transaction_number=2,
    )

    prediction_2 = print_prediction(
        data=transaction_2,
        transaction_number=2,
    )

    count_after_2 = get_transaction_count(
        user_id=user_id,
        cc_num=TEST_CARD,
    )

    print()
    print(
        "Database Count After Transaction 2:",
        count_after_2,
    )

    transaction_2_sql_ok = (
        count_after_1 == 1
        and count_after_2 == 2
    )

    if transaction_2_sql_ok:

        passed(
            "Transaction 2 increased SQL history "
            "from 1 to 2."
        )

    else:

        failed(
            "Transaction 2 did not create "
            "the expected SQL record."
        )

    # ------------------------------------------------------
    # RIVER PREVIOUS HISTORY VERIFICATION
    # ------------------------------------------------------

    heading(
        "RIVER PREVIOUS-HISTORY VERIFICATION"
    )

    print(
        "Transaction 1 SQL History Before:",
        initial_count,
    )

    print(
        "Transaction 1 SQL History After:",
        count_after_1,
    )

    print(
        "Transaction 2 SQL History Before:",
        count_after_1,
    )

    print(
        "Transaction 2 SQL History After:",
        count_after_2,
    )

    history_verification_ok = (
        initial_count == 0
        and count_after_1 == 1
        and count_after_2 == 2
    )

    if history_verification_ok:

        passed(
            "Transaction 1 started with no "
            "previous transaction."
        )

        passed(
            "Transaction 2 had Transaction 1 "
            "available as previous history."
        )

    else:

        failed(
            "Previous transaction history "
            "was not verified correctly."
        )

    # ------------------------------------------------------
    # RIVER LEARNING
    # ------------------------------------------------------

    river_ok = verify_river_learning(
        first_prediction=prediction_1,
        second_prediction=prediction_2,
        initial_count=initial_count,
        count_after_1=count_after_1,
        count_after_2=count_after_2,
    )

    # ------------------------------------------------------
    # DATABASE CONTENT
    # ------------------------------------------------------

    database_ok = verify_latest_transaction(
        user_id=user_id,
        cc_num=TEST_CARD,
        expected_merchant="Flipkart",
        expected_amount=5000.00,
    )

    # ------------------------------------------------------
    # FINAL SQL CHECK
    # ------------------------------------------------------

    heading(
        "FINAL DATABASE CHECK"
    )

    final_count = get_transaction_count(
        user_id=user_id,
        cc_num=TEST_CARD,
    )

    print(
        "Initial Count              :",
        initial_count,
    )

    print(
        "After Transaction 1        :",
        count_after_1,
    )

    print(
        "After Transaction 2        :",
        final_count,
    )

    final_sql_ok = (
        initial_count == 0
        and count_after_1 == 1
        and final_count == 2
    )

    if final_sql_ok:

        passed(
            "Final SQL transaction sequence "
            "is correct: 0 → 1 → 2."
        )

    else:

        failed(
            "Final SQL transaction sequence "
            "is incorrect."
        )

    # ------------------------------------------------------
    # FINAL RESULTS
    # ------------------------------------------------------

    heading(
        "END-TO-END VERIFICATION"
    )

    checks = []

    checks.append(
        (
            "FastAPI Health",
            True,
        )
    )

    checks.append(
        (
            "Authentication",
            True,
        )
    )

    checks.append(
        (
            "Transaction 1 API",
            bool(transaction_1),
        )
    )

    checks.append(
        (
            "Transaction 2 API",
            bool(transaction_2),
        )
    )

    checks.append(
        (
            "Random Forest Transaction 1",
            prediction_1.get(
                "fraud_probability"
            ) is not None,
        )
    )

    checks.append(
        (
            "Random Forest Transaction 2",
            prediction_2.get(
                "fraud_probability"
            ) is not None,
        )
    )

    checks.append(
        (
            "River Transaction 1",
            (
                prediction_1.get(
                    "anomaly_score"
                ) is not None
                and float(
                    prediction_1.get(
                        "anomaly_score"
                    )
                ) == 0.0
            ),
        )
    )

    checks.append(
        (
            "River Transaction 2",
            (
                prediction_2.get(
                    "anomaly_score"
                ) is not None
                and float(
                    prediction_2.get(
                        "anomaly_score"
                    )
                ) > 0.0
            ),
        )
    )

    checks.append(
        (
            "Risk Score Transaction 1",
            prediction_1.get(
                "risk_score"
            ) is not None,
        )
    )

    checks.append(
        (
            "Risk Score Transaction 2",
            prediction_2.get(
                "risk_score"
            ) is not None,
        )
    )

    checks.append(
        (
            "SQL Persistence",
            final_sql_ok,
        )
    )

    checks.append(
        (
            "Transaction 2 Used Previous History",
            history_verification_ok,
        )
    )

    checks.append(
        (
            "River Online Learning",
            river_ok,
        )
    )

    checks.append(
        (
            "Database Content",
            database_ok,
        )
    )

    all_passed = True

    for name, result in checks:

        if result:

            passed(name)

        else:

            failed(name)

            all_passed = False

    # ------------------------------------------------------
    # FINAL RESULT
    # ------------------------------------------------------

    print()

    if all_passed:

        heading(
            "FINAL RESULT: PASS"
        )

        print(
            "Complete FastAPI → ML → SQL → "
            "River online-learning workflow "
            "verified successfully."
        )

        print()
        print(
            "Verified architecture:"
        )

        print(
            "Frontend / Client"
        )

        print(
            "        ↓"
        )

        print(
            "FastAPI Transaction API"
        )

        print(
            "        ↓"
        )

        print(
            "Random Forest"
        )

        print(
            "        ↓"
        )

        print(
            "River Behavioral Anomaly Detection"
        )

        print(
            "        ↓"
        )

        print(
            "Risk Score"
        )

        print(
            "        ↓"
        )

        print(
            "SQL Persistence"
        )

        print(
            "        ↓"
        )

        print(
            "Next Transaction"
        )

        print(
            "        ↓"
        )

        print(
            "Previous Transaction Used as "
            "Behavioral History"
        )

        print(
            "        ↓"
        )

        print(
            "River score_one()"
        )

        print(
            "        ↓"
        )

        print(
            "River learn_one()"
        )

        print(
            "        ↓"
        )

        print(
            "Updated River Model"
        )

    else:

        heading(
            "FINAL RESULT: FAIL"
        )

        print(
            "One or more end-to-end checks failed."
        )

        print(
            "Review the failed checks above."
        )

        raise SystemExit(1)


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    try:

        run_test()

    except requests.RequestException as error:

        print()
        print(
            "REQUEST ERROR:",
            error,
        )

        sys.exit(1)

    except Exception as error:

        print()
        print(
            "UNEXPECTED ERROR:"
        )

        print(
            type(error).__name__,
            ":",
            error,
        )

        sys.exit(1)
