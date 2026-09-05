"""Focused API audit using unique test data."""
import json
import time
import urllib.request
import urllib.error

BASE_URL = "http://localhost:8000"
API_PREFIX = "/api/v1"
results = []
passed = failed = blocked = 0


def req(method, path, token=None, body=None):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            b = resp.read().decode()
            try:
                return resp.status, json.loads(b)
            except Exception:
                return resp.status, b
    except urllib.error.HTTPError as e:
        b = e.read().decode()
        try:
            return e.code, json.loads(b)
        except Exception:
            return e.code, b
    except Exception as e:
        return None, str(e)


def rec(name, method, path, status, expected, body=None):
    global passed, failed, blocked
    if status is None:
        result = "BLOCKED"; blocked += 1
    elif status == expected:
        result = "PASS"; passed += 1
    else:
        result = "FAIL"; failed += 1
    results.append({"name": name, "method": method, "path": path,
                    "expected": expected, "actual": status, "result": result,
                    "error": body if isinstance(body, str) else json.dumps(body)[:300] if body else ""})
    print(f"[{result}] {method} {path} -> {status} (expected {expected})")
    if result == "FAIL":
        print(f"       Error: {body}")


ts = int(time.time())
username = f"audit_{ts}"
email = f"{username}@test.com"
phone = f"9{str(ts)[-9:]}"

print("=== AUTH ===")
reg = {"full_name": "Audit User", "email": email, "username": username,
       "phone_number": phone, "password": "TestPass123!"}
s, b = req("POST", f"{API_PREFIX}/auth/register", body=reg)
rec("Register", "POST", f"{API_PREFIX}/auth/register", s, 201, b)

s, b = req("POST", f"{API_PREFIX}/auth/login", body={"identifier": username, "password": "TestPass123!"})
rec("Login", "POST", f"{API_PREFIX}/auth/login", s, 200, b)
token = b.get("access_token") if isinstance(b, dict) else None

s, b = req("POST", f"{API_PREFIX}/auth/login", body={"identifier": username, "password": "wrong"})
rec("Login bad pw", "POST", f"{API_PREFIX}/auth/login", s, 401, b)

print("=== PROFILE ===")
if token:
    for p in ["", "/statistics", "/recent-transactions", "/recent-predictions",
              "/dashboard", "/summary", "/refresh", "/status"]:
        s, b = req("GET", f"{API_PREFIX}/profile{p}", token=token)
        rec(f"Profile {p or '/'}", "GET", f"{API_PREFIX}/profile{p}", s, 200, b)

print("=== DASHBOARD ===")
if token:
    for p in ["/summary", "/status-chart", "/risk-chart", "/alerts",
              "/transactions", "/predictions", "/statistics", "/refresh"]:
        s, b = req("GET", f"{API_PREFIX}/dashboard{p}", token=token)
        rec(f"Dashboard {p}", "GET", f"{API_PREFIX}/dashboard{p}", s, 200, b)

print("=== TRANSACTIONS ===")
if token:
    s, b = req("GET", f"{API_PREFIX}/transactions/", token=token)
    rec("Get transactions", "GET", f"{API_PREFIX}/transactions/", s, 200, b)
    s, b = req("GET", f"{API_PREFIX}/transactions/summary/stats", token=token)
    rec("Summary stats", "GET", f"{API_PREFIX}/transactions/summary/stats", s, 200, b)
    s, b = req("GET", f"{API_PREFIX}/transactions/1", token=token)
    rec("Get tx 1", "GET", f"{API_PREFIX}/transactions/1", s, 200, b)
    s, b = req("GET", f"{API_PREFIX}/transactions/999999", token=token)
    rec("Get tx missing", "GET", f"{API_PREFIX}/transactions/999999", s, 404, b)
    s, b = req("GET", f"{API_PREFIX}/transactions/abc", token=token)
    rec("Get tx invalid", "GET", f"{API_PREFIX}/transactions/abc", s, 422, b)
    # create-fraud / create-genuine (known error scenario)
    s, b = req("POST", f"{API_PREFIX}/transactions/create-fraud", token=token)
    rec("Create fraud", "POST", f"{API_PREFIX}/transactions/create-fraud", s, 200, b)
    s, b = req("POST", f"{API_PREFIX}/transactions/create-genuine", token=token)
    rec("Create genuine", "POST", f"{API_PREFIX}/transactions/create-genuine", s, 200, b)

print(f"\nTOTAL: {passed+failed+blocked}  PASSED: {passed}  FAILED: {failed}  BLOCKED: {blocked}")
print("\n=== FAILURES ===")
for r in results:
    if r["result"] == "FAIL":
        print(f"  [{r['method']}] {r['path']} expected {r['expected']} got {r['actual']}")
        print(f"    {r['error']}")