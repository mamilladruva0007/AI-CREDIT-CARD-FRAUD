"""
Complete FastAPI Backend API Test Suite

Tests:
    - Root
    - Health
    - Authentication
    - Authorization
    - Profile
    - Dashboard
    - Transactions

Important:
    The transaction GET test does NOT assume transaction_id = 1.

    It creates a transaction first, prints the complete response,
    extracts transaction_id from the response, and then tests
    GET /transactions/{transaction_id}.
"""

import json
import time
import urllib.error
import urllib.request


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://127.0.0.1:8000"
API_PREFIX = "/api/v1"

TEST_PASSWORD = "TestPass123!"
NEW_PASSWORD = "NewPass123!"

results = []

passed = 0
failed = 0
blocked = 0


# ============================================================
# HTTP REQUEST
# ============================================================

def make_request(
    method,
    path,
    token=None,
    body=None,
):
    """
    Execute an HTTP request.

    Returns:
        status_code, response_body
    """

    url = f"{BASE_URL}{path}"

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    if token:
        headers["Authorization"] = (
            f"Bearer {token}"
        )

    data = None

    if body is not None:
        data = json.dumps(
            body
        ).encode("utf-8")

    request = urllib.request.Request(
        url=url,
        data=data,
        headers=headers,
        method=method,
    )

    try:

        with urllib.request.urlopen(
            request
        ) as response:

            status = response.status

            raw_body = response.read().decode(
                "utf-8",
                errors="replace",
            )

            try:
                response_body = json.loads(
                    raw_body
                )

            except json.JSONDecodeError:
                response_body = raw_body

            return status, response_body

    except urllib.error.HTTPError as error:

        status = error.code

        raw_body = error.read().decode(
            "utf-8",
            errors="replace",
        )

        try:
            response_body = json.loads(
                raw_body
            )

        except json.JSONDecodeError:
            response_body = raw_body

        return status, response_body

    except Exception as error:

        return None, str(error)


# ============================================================
# RESULT HANDLER
# ============================================================

def record_test(
    name,
    method,
    path,
    status,
    expected,
    body=None,
    error="",
):
    global passed
    global failed
    global blocked

    if status is None:

        result = "BLOCKED"
        blocked += 1

    elif status == expected:

        result = "PASS"
        passed += 1

    else:

        result = "FAIL"
        failed += 1

    if error:

        error_message = error

    elif isinstance(body, str):

        error_message = body

    elif body:

        try:
            error_message = json.dumps(
                body,
                default=str,
            )[:1000]

        except Exception:
            error_message = str(body)

    else:

        error_message = ""

    results.append(
        {
            "name": name,
            "method": method,
            "path": path,
            "expected": expected,
            "actual": status,
            "result": result,
            "error": error_message,
        }
    )

    print(
        f"[{result}] "
        f"{method} {path} "
        f"-> {status} "
        f"(expected {expected})"
    )

    if result in (
        "FAIL",
        "BLOCKED",
    ):

        print(
            f"       Error: "
            f"{error_message}"
        )


# ============================================================
# SECTION
# ============================================================

def section(title):

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ============================================================
# EXTRACT TRANSACTION ID
# ============================================================

def extract_transaction_id(
    body,
):
    """
    Extract transaction_id from common API response formats.

    Supported:

        {
            "transaction_id": 123
        }

        {
            "id": 123
        }

        {
            "transaction": {
                "transaction_id": 123
            }
        }

        {
            "data": {
                "transaction_id": 123
            }
        }

        {
            "data": {
                "transaction": {
                    "transaction_id": 123
                }
            }
        }

    Returns:
        transaction ID or None
    """

    if not isinstance(
        body,
        dict,
    ):
        return None

    # --------------------------------------------------------
    # Direct transaction_id
    # --------------------------------------------------------

    transaction_id = body.get(
        "transaction_id"
    )

    if transaction_id is not None:

        return transaction_id


    # --------------------------------------------------------
    # Direct id
    # --------------------------------------------------------

    transaction_id = body.get(
        "id"
    )

    if transaction_id is not None:

        return transaction_id


    # --------------------------------------------------------
    # Nested transaction
    # --------------------------------------------------------

    transaction = body.get(
        "transaction"
    )

    if isinstance(
        transaction,
        dict,
    ):

        transaction_id = transaction.get(
            "transaction_id"
        )

        if transaction_id is not None:

            return transaction_id

        transaction_id = transaction.get(
            "id"
        )

        if transaction_id is not None:

            return transaction_id


    # --------------------------------------------------------
    # Nested data
    # --------------------------------------------------------

    data = body.get(
        "data"
    )

    if isinstance(
        data,
        dict,
    ):

        transaction_id = data.get(
            "transaction_id"
        )

        if transaction_id is not None:

            return transaction_id

        transaction_id = data.get(
            "id"
        )

        if transaction_id is not None:

            return transaction_id


        transaction = data.get(
            "transaction"
        )

        if isinstance(
            transaction,
            dict,
        ):

            transaction_id = (
                transaction.get(
                    "transaction_id"
                )
            )

            if transaction_id is not None:

                return transaction_id

            transaction_id = (
                transaction.get("id")
            )

            if transaction_id is not None:

                return transaction_id


    return None


# ============================================================
# 1. HEALTH & ROOT
# ============================================================

section(
    "HEALTH & ROOT"
)


status, body = make_request(
    "GET",
    "/",
)

record_test(
    "Root",
    "GET",
    "/",
    status,
    200,
    body,
)


status, body = make_request(
    "GET",
    "/health",
)

record_test(
    "Health",
    "GET",
    "/health",
    status,
    200,
    body,
)


# ============================================================
# 2. AUTHENTICATION
# ============================================================

section(
    "AUTHENTICATION"
)


# ------------------------------------------------------------
# Unique test credentials
# ------------------------------------------------------------

unique_id = str(
    int(time.time() * 1000)
)

test_username = (
    f"testuser_{unique_id[-10:]}"
)

test_email = (
    f"{test_username}@test.com"
)

test_phone = (
    "9" + unique_id[-9:]
)


register_body = {
    "full_name": "API Test User",
    "email": test_email,
    "username": test_username,
    "phone_number": test_phone,
    "password": TEST_PASSWORD,
}


print()
print("Test user:")
print(
    f"  Username : {test_username}"
)
print(
    f"  Email    : {test_email}"
)
print(
    f"  Phone    : {test_phone}"
)


# ------------------------------------------------------------
# Register
# ------------------------------------------------------------

status, body = make_request(
    "POST",
    f"{API_PREFIX}/auth/register",
    body=register_body,
)

record_test(
    "Register new user",
    "POST",
    f"{API_PREFIX}/auth/register",
    status,
    201,
    body,
)


# ------------------------------------------------------------
# Login
# ------------------------------------------------------------

login_body = {
    "identifier": test_username,
    "password": TEST_PASSWORD,
}


status, body = make_request(
    "POST",
    f"{API_PREFIX}/auth/login",
    body=login_body,
)

record_test(
    "Login valid credentials",
    "POST",
    f"{API_PREFIX}/auth/login",
    status,
    200,
    body,
)


token = None

if (
    status == 200
    and isinstance(body, dict)
):

    token = body.get(
        "access_token"
    )


# ------------------------------------------------------------
# Invalid password
# ------------------------------------------------------------

bad_password_body = {
    "identifier": test_username,
    "password": "WrongPass123!",
}


status, body = make_request(
    "POST",
    f"{API_PREFIX}/auth/login",
    body=bad_password_body,
)

record_test(
    "Login invalid password",
    "POST",
    f"{API_PREFIX}/auth/login",
    status,
    401,
    body,
)


# ------------------------------------------------------------
# Invalid username
# ------------------------------------------------------------

invalid_user_body = {
    "identifier": "nonexistent_user_xyz",
    "password": TEST_PASSWORD,
}


status, body = make_request(
    "POST",
    f"{API_PREFIX}/auth/login",
    body=invalid_user_body,
)

record_test(
    "Login invalid username",
    "POST",
    f"{API_PREFIX}/auth/login",
    status,
    401,
    body,
)


# ------------------------------------------------------------
# Missing password
# ------------------------------------------------------------

missing_login_body = {
    "identifier": test_username
}


status, body = make_request(
    "POST",
    f"{API_PREFIX}/auth/login",
    body=missing_login_body,
)

record_test(
    "Login missing password",
    "POST",
    f"{API_PREFIX}/auth/login",
    status,
    422,
    body,
)


# ------------------------------------------------------------
# Duplicate registration
# ------------------------------------------------------------

status, body = make_request(
    "POST",
    f"{API_PREFIX}/auth/register",
    body=register_body,
)

record_test(
    "Register duplicate user",
    "POST",
    f"{API_PREFIX}/auth/register",
    status,
    400,
    body,
)


# ------------------------------------------------------------
# Invalid email
# ------------------------------------------------------------

invalid_email_body = dict(
    register_body
)

invalid_email_body[
    "email"
] = "not-an-email"


status, body = make_request(
    "POST",
    f"{API_PREFIX}/auth/register",
    body=invalid_email_body,
)

record_test(
    "Register invalid email",
    "POST",
    f"{API_PREFIX}/auth/register",
    status,
    422,
    body,
)


# ============================================================
# 3. UNAUTHORIZED ACCESS
# ============================================================

section(
    "UNAUTHORIZED ACCESS"
)


unauthorized_endpoints = [
    (
        "GET",
        f"{API_PREFIX}/dashboard/summary",
    ),
    (
        "GET",
        f"{API_PREFIX}/dashboard/statistics",
    ),
    (
        "GET",
        f"{API_PREFIX}/transactions/",
    ),
    (
        "GET",
        f"{API_PREFIX}/transactions/1",
    ),
    (
        "GET",
        f"{API_PREFIX}/profile",
    ),
    (
        "GET",
        f"{API_PREFIX}/profile/statistics",
    ),
    (
        "GET",
        f"{API_PREFIX}/profile/dashboard",
    ),
    (
        "GET",
        f"{API_PREFIX}/profile/summary",
    ),
    (
        "GET",
        f"{API_PREFIX}/profile/status",
    ),
    (
        "GET",
        f"{API_PREFIX}/transactions/summary/stats",
    ),
]


for method, path in unauthorized_endpoints:

    status, body = make_request(
        method,
        path,
    )

    record_test(
        f"Unauthorized {path}",
        method,
        path,
        status,
        401,
        body,
    )


# ------------------------------------------------------------
# Invalid JWT
# ------------------------------------------------------------

status, body = make_request(
    "GET",
    f"{API_PREFIX}/profile",
    token="invalid.token.here",
)

record_test(
    "Invalid JWT",
    "GET",
    f"{API_PREFIX}/profile",
    status,
    401,
    body,
)


# ============================================================
# 4. PROFILE
# ============================================================

section(
    "PROFILE"
)


if token:

    # --------------------------------------------------------
    # Get profile
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/profile",
        token=token,
    )

    record_test(
        "Get profile",
        "GET",
        f"{API_PREFIX}/profile",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/profile/statistics",
        token=token,
    )

    record_test(
        "Profile statistics",
        "GET",
        f"{API_PREFIX}/profile/statistics",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Recent transactions
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/profile/recent-transactions",
        token=token,
    )

    record_test(
        "Profile recent transactions",
        "GET",
        f"{API_PREFIX}/profile/recent-transactions",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Recent predictions
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/profile/recent-predictions",
        token=token,
    )

    record_test(
        "Profile recent predictions",
        "GET",
        f"{API_PREFIX}/profile/recent-predictions",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Dashboard
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/profile/dashboard",
        token=token,
    )

    record_test(
        "Profile dashboard",
        "GET",
        f"{API_PREFIX}/profile/dashboard",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/profile/summary",
        token=token,
    )

    record_test(
        "Profile summary",
        "GET",
        f"{API_PREFIX}/profile/summary",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Refresh
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/profile/refresh",
        token=token,
    )

    record_test(
        "Profile refresh",
        "GET",
        f"{API_PREFIX}/profile/refresh",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Status
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/profile/status",
        token=token,
    )

    record_test(
        "Profile status",
        "GET",
        f"{API_PREFIX}/profile/status",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Update profile
    # --------------------------------------------------------

    update_profile_body = {
        "full_name": "Updated API Test User"
    }


    status, body = make_request(
        "PUT",
        f"{API_PREFIX}/profile",
        token=token,
        body=update_profile_body,
    )

    record_test(
        "Update profile",
        "PUT",
        f"{API_PREFIX}/profile",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Wrong current password
    # --------------------------------------------------------

    change_password_bad = {
        "current_password": "WrongPass123!",
        "new_password": NEW_PASSWORD,
    }


    status, body = make_request(
        "PUT",
        f"{API_PREFIX}/profile/change-password",
        token=token,
        body=change_password_bad,
    )

    record_test(
        "Change password wrong current",
        "PUT",
        f"{API_PREFIX}/profile/change-password",
        status,
        400,
        body,
    )


    # --------------------------------------------------------
    # Valid password change
    # --------------------------------------------------------

    change_password_valid = {
        "current_password": TEST_PASSWORD,
        "new_password": NEW_PASSWORD,
    }


    status, body = make_request(
        "PUT",
        f"{API_PREFIX}/profile/change-password",
        token=token,
        body=change_password_valid,
    )

    record_test(
        "Change password valid",
        "PUT",
        f"{API_PREFIX}/profile/change-password",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Login after password change
    # --------------------------------------------------------

    new_login_body = {
        "identifier": test_username,
        "password": NEW_PASSWORD,
    }


    status, body = make_request(
        "POST",
        f"{API_PREFIX}/auth/login",
        body=new_login_body,
    )

    record_test(
        "Login after password change",
        "POST",
        f"{API_PREFIX}/auth/login",
        status,
        200,
        body,
    )


    if (
        status == 200
        and isinstance(body, dict)
        and body.get("access_token")
    ):

        token = body[
            "access_token"
        ]


# ------------------------------------------------------------
# Profile health
# ------------------------------------------------------------

status, body = make_request(
    "GET",
    f"{API_PREFIX}/profile/health",
)

record_test(
    "Profile health",
    "GET",
    f"{API_PREFIX}/profile/health",
    status,
    200,
    body,
)


# ============================================================
# 5. DASHBOARD
# ============================================================

section(
    "DASHBOARD"
)


if token:

    dashboard_endpoints = [
        (
            "GET",
            f"{API_PREFIX}/dashboard/summary",
            "Dashboard summary",
        ),
        (
            "GET",
            f"{API_PREFIX}/dashboard/status-chart",
            "Dashboard status chart",
        ),
        (
            "GET",
            f"{API_PREFIX}/dashboard/risk-chart",
            "Dashboard risk chart",
        ),
        (
            "GET",
            f"{API_PREFIX}/dashboard/alerts",
            "Dashboard alerts",
        ),
        (
            "GET",
            f"{API_PREFIX}/dashboard/transactions",
            "Dashboard transactions",
        ),
        (
            "GET",
            f"{API_PREFIX}/dashboard/predictions",
            "Dashboard predictions",
        ),
        (
            "GET",
            f"{API_PREFIX}/dashboard/statistics",
            "Dashboard statistics",
        ),
        (
            "GET",
            f"{API_PREFIX}/dashboard/refresh",
            "Dashboard refresh",
        ),
    ]


    for method, path, name in dashboard_endpoints:

        status, body = make_request(
            method,
            path,
            token=token,
        )

        record_test(
            name,
            method,
            path,
            status,
            200,
            body,
        )


# ------------------------------------------------------------
# System status
# ------------------------------------------------------------

status, body = make_request(
    "GET",
    f"{API_PREFIX}/dashboard/system-status",
)

record_test(
    "Dashboard system status",
    "GET",
    f"{API_PREFIX}/dashboard/system-status",
    status,
    200,
    body,
)


# ============================================================
# 6. TRANSACTIONS
# ============================================================

section(
    "TRANSACTIONS"
)


created_transaction_id = None


if token:

    # --------------------------------------------------------
    # Get all transactions
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/transactions/",
        token=token,
    )

    record_test(
        "Get all transactions",
        "GET",
        f"{API_PREFIX}/transactions/",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # Transaction summary
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/transactions/summary/stats",
        token=token,
    )

    record_test(
        "Transaction summary",
        "GET",
        f"{API_PREFIX}/transactions/summary/stats",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # CREATE TRANSACTION
    # --------------------------------------------------------

    create_transaction_body = {
        "cc_num": "4111111111111111",
        "merchant": "API Test Merchant",
        "category": "Shopping",
        "amount": 150.00,
        "transaction_time": (
            "2026-08-21T14:00:00"
        ),
        "city": "Hyderabad",
        "state": "Telangana",
        "zip": "500001",
        "lat": 17.385044,
        "longitude": 78.486671,
        "device_identifier": (
            "API-TEST-DEVICE"
        ),
        "device_type": "Mobile",
        "transaction_source": "API Test",
    }


    status, body = make_request(
        "POST",
        f"{API_PREFIX}/transactions/",
        token=token,
        body=create_transaction_body,
    )


    record_test(
        "Create transaction",
        "POST",
        f"{API_PREFIX}/transactions/",
        status,
        201,
        body,
    )


    # --------------------------------------------------------
    # PRINT COMPLETE RESPONSE
    # --------------------------------------------------------

    print()
    print(
        "CREATE TRANSACTION RESPONSE:"
    )
    print("-" * 60)

    try:

        print(
            json.dumps(
                body,
                indent=2,
                default=str,
            )
        )

    except Exception:

        print(body)

    print("-" * 60)


    # --------------------------------------------------------
    # EXTRACT TRANSACTION ID
    # --------------------------------------------------------

    created_transaction_id = (
        extract_transaction_id(
            body
        )
    )


    print()
    print(
        "Extracted transaction ID:",
        created_transaction_id,
    )


    # --------------------------------------------------------
    # GET CREATED TRANSACTION
    # --------------------------------------------------------

    if (
        status == 201
        and created_transaction_id
        is not None
    ):

        transaction_path = (
            f"{API_PREFIX}/transactions/"
            f"{created_transaction_id}"
        )


        status, body = make_request(
            "GET",
            transaction_path,
            token=token,
        )


        record_test(
            "Get created transaction",
            "GET",
            transaction_path,
            status,
            200,
            body,
        )

    elif status == 201:

        record_test(
            "Get created transaction",
            "GET",
            (
                f"{API_PREFIX}/transactions/"
                "<created_id>"
            ),
            None,
            200,
            error=(
                "Transaction was created with "
                "HTTP 201, but the response did "
                "not contain transaction_id or id."
            ),
        )


    # --------------------------------------------------------
    # NONEXISTENT TRANSACTION
    # --------------------------------------------------------

    nonexistent_id = 999999999


    status, body = make_request(
        "GET",
        (
            f"{API_PREFIX}/transactions/"
            f"{nonexistent_id}"
        ),
        token=token,
    )


    record_test(
        "Get nonexistent transaction",
        "GET",
        (
            f"{API_PREFIX}/transactions/"
            f"{nonexistent_id}"
        ),
        status,
        404,
        body,
    )


    # --------------------------------------------------------
    # INVALID TRANSACTION ID
    # --------------------------------------------------------

    status, body = make_request(
        "GET",
        f"{API_PREFIX}/transactions/abc",
        token=token,
    )


    record_test(
        "Get invalid transaction ID",
        "GET",
        f"{API_PREFIX}/transactions/abc",
        status,
        422,
        body,
    )


    # --------------------------------------------------------
    # NEGATIVE AMOUNT
    # --------------------------------------------------------

    negative_amount_body = dict(
        create_transaction_body
    )

    negative_amount_body[
        "amount"
    ] = -100


    status, body = make_request(
        "POST",
        f"{API_PREFIX}/transactions/",
        token=token,
        body=negative_amount_body,
    )


    record_test(
        "Create transaction negative amount",
        "POST",
        f"{API_PREFIX}/transactions/",
        status,
        422,
        body,
    )


    # --------------------------------------------------------
    # MISSING REQUIRED FIELDS
    # --------------------------------------------------------

    missing_transaction_body = {
        "merchant": "Test Merchant"
    }


    status, body = make_request(
        "POST",
        f"{API_PREFIX}/transactions/",
        token=token,
        body=missing_transaction_body,
    )


    record_test(
        "Create transaction missing fields",
        "POST",
        f"{API_PREFIX}/transactions/",
        status,
        422,
        body,
    )


    # --------------------------------------------------------
    # CREATE FRAUD TRANSACTION
    # --------------------------------------------------------

    status, body = make_request(
        "POST",
        f"{API_PREFIX}/transactions/create-fraud",
        token=token,
    )


    record_test(
        "Create fraud transaction",
        "POST",
        f"{API_PREFIX}/transactions/create-fraud",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # CREATE GENUINE TRANSACTION
    # --------------------------------------------------------

    status, body = make_request(
        "POST",
        f"{API_PREFIX}/transactions/create-genuine",
        token=token,
    )


    record_test(
        "Create genuine transaction",
        "POST",
        f"{API_PREFIX}/transactions/create-genuine",
        status,
        200,
        body,
    )


    # --------------------------------------------------------
    # DELETE NONEXISTENT TRANSACTION
    # --------------------------------------------------------

    status, body = make_request(
        "DELETE",
        (
            f"{API_PREFIX}/transactions/"
            f"{nonexistent_id}"
        ),
        token=token,
    )


    record_test(
        "Delete nonexistent transaction",
        "DELETE",
        (
            f"{API_PREFIX}/transactions/"
            f"{nonexistent_id}"
        ),
        status,
        404,
        body,
    )


# ============================================================
# 7. SUMMARY
# ============================================================

section(
    "TEST SUMMARY"
)


total_tests = (
    passed
    + failed
    + blocked
)


print()
print(
    f"Total tests : {total_tests}"
)
print(
    f"PASSED      : {passed}"
)
print(
    f"FAILED      : {failed}"
)
print(
    f"BLOCKED     : {blocked}"
)


# ============================================================
# FAILED TESTS
# ============================================================

section(
    "FAILED TESTS"
)


failed_tests = [
    item
    for item in results
    if item["result"] == "FAIL"
]


if not failed_tests:

    print("None")

else:

    for item in failed_tests:

        print()

        print(
            f"[{item['method']}] "
            f"{item['path']}"
        )

        print(
            f"  Name     : "
            f"{item['name']}"
        )

        print(
            f"  Expected : "
            f"{item['expected']}"
        )

        print(
            f"  Actual   : "
            f"{item['actual']}"
        )

        print(
            f"  Error    : "
            f"{item['error']}"
        )


# ============================================================
# BLOCKED TESTS
# ============================================================

section(
    "BLOCKED TESTS"
)


blocked_tests = [
    item
    for item in results
    if item["result"] == "BLOCKED"
]


if not blocked_tests:

    print("None")

else:

    for item in blocked_tests:

        print()

        print(
            f"[{item['method']}] "
            f"{item['path']}"
        )

        print(
            f"  Name   : "
            f"{item['name']}"
        )

        print(
            f"  Reason : "
            f"{item['error']}"
        )


# ============================================================
# FINAL STATUS
# ============================================================

print()

if (
    failed == 0
    and blocked == 0
):

    print(
        "=" * 60
    )

    print(
        "ALL TESTS PASSED"
    )

    print(
        "=" * 60
    )

else:

    print(
        "=" * 60
    )

    print(
        "TEST SUITE COMPLETED "
        "WITH FAILURES"
    )

    print(
        "=" * 60
    )


# ============================================================
# EXIT CODE
# ============================================================

if (
    failed > 0
    or blocked > 0
):

    raise SystemExit(1)

else:

    raise SystemExit(0)