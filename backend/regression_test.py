import json
import sys
import time
import urllib.error
import urllib.request

BASE_URL = "http://127.0.0.1:8000"
API_PREFIX = "/api/v1"
TIMEOUT = 60

results = []
passed = 0
failed = 0
blocked = 0


def request(method, path, token=None, body=None):
    url = f"{BASE_URL}{path}"

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = None

    if body is not None:
        data = json.dumps(body).encode("utf-8")

    req = urllib.request.Request(
        url=url,
        data=data,
        headers=headers,
        method=method,
    )

    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
            raw = response.read().decode("utf-8")

            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                payload = raw

            return response.status, payload

    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8")

        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = raw

        return error.code, payload

    except Exception as error:
        return None, str(error)


def test(name, method, path, expected, token=None, body=None):
    global passed, failed, blocked

    status, response = request(
        method=method,
        path=path,
        token=token,
        body=body,
    )

    if status is None:
        result = "BLOCKED"
        blocked += 1
    elif status == expected:
        result = "PASS"
        passed += 1
    else:
        result = "FAIL"
        failed += 1

    results.append(
        {
            "name": name,
            "method": method,
            "path": path,
            "expected": expected,
            "actual": status,
            "result": result,
            "response": response,
        }
    )

    print(
        f"[{result}] "
        f"{method} {path} -> {status} "
        f"(expected {expected})"
    )

    if result != "PASS":
        print(f"       Response: {response}")

    return status, response


def section(title):
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)


def create_database_customer(user_id, email, phone):
    section("CREATE CUSTOMER")

    try:
        sys.path.insert(0, ".")

        from app.database.connection import SessionLocal
        from app.models.customer import Customer

        db = SessionLocal()

        try:
            customer = Customer(
                user_id=user_id,
                name="Regression Customer",
                email=email,
                phone_number=phone,
                password_hash="not_used",
                gender="Male",
                city="Hyderabad",
                state="Telangana",
                zip="500001",
                lat=17.385,
                longitude=78.4867,
                email_verified=False,
                phone_verified=False,
                account_status="ACTIVE",
            )

            db.add(customer)
            db.commit()
            db.refresh(customer)

            print(
                f"[PASS] Customer created "
                f"with ID: {customer.customer_id}"
            )

            return customer.customer_id

        finally:
            db.close()

    except Exception as error:
        print(f"[FAIL] Customer creation failed: {error}")
        return None


def main():
    global passed, failed, blocked

    timestamp = int(time.time())

    username = f"regression_{timestamp}"
    email = f"{username}@test.com"
    phone = f"9{str(timestamp)[-9:]}"

    password = "TestPass123!"
    new_password = "NewPass123!"

    token = None
    user_id = None
    transaction_id = None

    # ============================================================
    # 1. SERVER
    # ============================================================

    section("SERVER")

    test(
        "Root endpoint",
        "GET",
        "/",
        200,
    )

    test(
        "Health endpoint",
        "GET",
        "/health",
        200,
    )

    # ============================================================
    # 2. AUTHENTICATION
    # ============================================================

    section("AUTHENTICATION")

    register_payload = {
        "full_name": "Regression User",
        "email": email,
        "username": username,
        "phone_number": phone,
        "password": password,
    }

    status, response = test(
        "Register user",
        "POST",
        f"{API_PREFIX}/auth/register",
        201,
        body=register_payload,
    )

    if isinstance(response, dict):
        user_id = response.get("id") or response.get("user_id")

    test(
        "Invalid email registration",
        "POST",
        f"{API_PREFIX}/auth/register",
        422,
        body={
            **register_payload,
            "email": "invalid-email",
        },
    )

    test(
        "Duplicate registration",
        "POST",
        f"{API_PREFIX}/auth/register",
        400,
        body=register_payload,
    )

    status, response = test(
        "Valid login",
        "POST",
        f"{API_PREFIX}/auth/login",
        200,
        body={
            "identifier": username,
            "password": password,
        },
    )

    if isinstance(response, dict):
        token = response.get("access_token")

    if not token:
        print()
        print("[BLOCKED] Login did not return access_token.")
        print("Cannot continue authenticated tests.")
        print()
        print_summary()
        return 1

    test(
        "Invalid password",
        "POST",
        f"{API_PREFIX}/auth/login",
        401,
        body={
            "identifier": username,
            "password": "WrongPassword123!",
        },
    )

    test(
        "Invalid username",
        "POST",
        f"{API_PREFIX}/auth/login",
        401,
        body={
            "identifier": "nonexistent_user_12345",
            "password": password,
        },
    )

    test(
        "Missing login password",
        "POST",
        f"{API_PREFIX}/auth/login",
        422,
        body={
            "identifier": username,
        },
    )

    # ============================================================
    # 3. UNAUTHORIZED ACCESS
    # ============================================================

    section("UNAUTHORIZED ACCESS")

    unauthorized_endpoints = [
        "/dashboard/summary",
        "/dashboard/statistics",
        "/transactions/",
        "/transactions/1",
        "/transactions/summary/stats",
        "/profile",
        "/profile/statistics",
        "/profile/recent-transactions",
        "/profile/recent-predictions",
        "/profile/dashboard",
        "/profile/summary",
        "/profile/status",
    ]

    for endpoint in unauthorized_endpoints:
        test(
            f"Unauthorized {endpoint}",
            "GET",
            f"{API_PREFIX}{endpoint}",
            401,
        )

    test(
        "Invalid JWT",
        "GET",
        f"{API_PREFIX}/profile",
        401,
        token="invalid.jwt.token",
    )

    # ============================================================
    # 4. PROFILE
    # ============================================================

    section("PROFILE")

    profile_endpoints = [
        "/profile",
        "/profile/statistics",
        "/profile/recent-transactions",
        "/profile/recent-predictions",
        "/profile/dashboard",
        "/profile/summary",
        "/profile/refresh",
        "/profile/status",
    ]

    for endpoint in profile_endpoints:
        test(
            f"Profile {endpoint}",
            "GET",
            f"{API_PREFIX}{endpoint}",
            200,
            token=token,
        )

    test(
        "Profile health",
        "GET",
        f"{API_PREFIX}/profile/health",
        200,
    )

    test(
        "Update profile",
        "PUT",
        f"{API_PREFIX}/profile",
        200,
        token=token,
        body={
            "full_name": "Updated Regression User",
        },
    )

    test(
        "Wrong current password",
        "PUT",
        f"{API_PREFIX}/profile/change-password",
        400,
        token=token,
        body={
            "current_password": "WrongPassword123!",
            "new_password": new_password,
        },
    )

    test(
        "Change password",
        "PUT",
        f"{API_PREFIX}/profile/change-password",
        200,
        token=token,
        body={
            "current_password": password,
            "new_password": new_password,
        },
    )

    status, response = test(
        "Login with new password",
        "POST",
        f"{API_PREFIX}/auth/login",
        200,
        body={
            "identifier": username,
            "password": new_password,
        },
    )

    if isinstance(response, dict) and response.get("access_token"):
        token = response["access_token"]

    # ============================================================
    # 5. CUSTOMER
    # ============================================================

    customer_id = create_database_customer(
        user_id=user_id,
        email=email,
        phone=phone,
    )

    if customer_id is None:
        blocked += 1

    # ============================================================
    # 6. DASHBOARD
    # ============================================================

    section("DASHBOARD")

    dashboard_endpoints = [
        "/dashboard/summary",
        "/dashboard/status-chart",
        "/dashboard/risk-chart",
        "/dashboard/alerts",
        "/dashboard/transactions",
        "/dashboard/predictions",
        "/dashboard/statistics",
        "/dashboard/refresh",
    ]

    for endpoint in dashboard_endpoints:
        test(
            f"Dashboard {endpoint}",
            "GET",
            f"{API_PREFIX}{endpoint}",
            200,
            token=token,
        )

    test(
        "Dashboard system status",
        "GET",
        f"{API_PREFIX}/dashboard/system-status",
        200,
    )

    # ============================================================
    # 7. TRANSACTIONS
    # ============================================================

    section("TRANSACTIONS")

    test(
        "Get transactions",
        "GET",
        f"{API_PREFIX}/transactions/",
        200,
        token=token,
    )

    test(
        "Transaction statistics",
        "GET",
        f"{API_PREFIX}/transactions/summary/stats",
        200,
        token=token,
    )

    test(
        "Create fraud transaction",
        "POST",
        f"{API_PREFIX}/transactions/create-fraud",
        200,
        token=token,
    )

    test(
        "Create genuine transaction",
        "POST",
        f"{API_PREFIX}/transactions/create-genuine",
        200,
        token=token,
    )

    transaction_payload = {
        "cc_num": "4111111111111111",
        "merchant": "Regression Test Merchant",
        "category": "Shopping",
        "amount": 150.00,
        "city": "Hyderabad",
        "state": "Telangana",
        "zip": "500001",
        "lat": 17.385,
        "longitude": 78.4867,
        "device_type": "Mobile",
        "transaction_source": "Regression Test",
    }

    status, response = test(
        "Create transaction",
        "POST",
        f"{API_PREFIX}/transactions/",
        201,
        token=token,
        body=transaction_payload,
    )

    if isinstance(response, dict):
        transaction_id = (
            response.get("transaction_id")
            or response.get("id")
        )

    # Get transactions after creation
    status, response = test(
        "Get transactions after creation",
        "GET",
        f"{API_PREFIX}/transactions/",
        200,
        token=token,
    )

    if isinstance(response, list):
        print(f"Total transactions returned: {len(response)}")

        if response and transaction_id is None:
            first = response[0]

            if isinstance(first, dict):
                transaction_id = (
                    first.get("transaction_id")
                    or first.get("id")
                )

    if transaction_id is not None:

        test(
            f"Get transaction {transaction_id}",
            "GET",
            f"{API_PREFIX}/transactions/{transaction_id}",
            200,
            token=token,
        )

        test(
            f"Predict transaction {transaction_id}",
            "POST",
            f"{API_PREFIX}/transactions/{transaction_id}/predict",
            200,
            token=token,
        )

    else:
        print("[BLOCKED] Could not determine transaction ID.")
        blocked += 1

    test(
        "Missing transaction",
        "GET",
        f"{API_PREFIX}/transactions/999999",
        404,
        token=token,
    )

    test(
        "Invalid transaction ID",
        "GET",
        f"{API_PREFIX}/transactions/abc",
        422,
        token=token,
    )

    test(
        "Transaction statistics after creation",
        "GET",
        f"{API_PREFIX}/transactions/summary/stats",
        200,
        token=token,
    )

    # ============================================================
    # 8. FINAL SUMMARY
    # ============================================================

    print_summary()

    if failed > 0 or blocked > 0:
        return 1

    return 0


def print_summary():
    total = passed + failed + blocked

    print()
    print("=" * 70)
    print("FINAL TEST SUMMARY")
    print("=" * 70)

    print(f"TOTAL   : {total}")
    print(f"PASSED  : {passed}")
    print(f"FAILED  : {failed}")
    print(f"BLOCKED : {blocked}")

    if failed == 0 and blocked == 0:
        print()
        print("ALL TESTS PASSED")
    else:
        print()
        print("SOME TESTS FAILED OR WERE BLOCKED")

    print()
    print("=" * 70)
    print("FAILURES")
    print("=" * 70)

    failures = [
        result
        for result in results
        if result["result"] in ("FAIL", "BLOCKED")
    ]

    if not failures:
        print("None")
        return

    for result in failures:
        print()
        print(f"[{result['result']}] {result['name']}")
        print(f"Method   : {result['method']}")
        print(f"Path     : {result['path']}")
        print(f"Expected : {result['expected']}")
        print(f"Actual   : {result['actual']}")
        print(f"Response : {result['response']}")


if __name__ == "__main__":
    sys.exit(main())