import sys
import traceback

sys.path.insert(0, ".")

RESULTS = []


def check(name, fn):
    try:
        result = fn()
        RESULTS.append(f"[PASS] {name}: {result}")
    except Exception as exc:
        RESULTS.append(f"[FAIL] {name}: {exc}")
        tb = traceback.format_exc()
        RESULTS.append(tb)


def test_import():
    import app.main  # noqa: F401
    return "App imported OK"


def test_models():
    from app.database.base import Base
    import app.models  # noqa: F401

    # Force mapper configuration - this triggers the relationship validation
    from sqlalchemy.orm import configure_mappers
    configure_mappers()

    # Verify relationships
    from app.models.user import User
    from app.models.customer import Customer
    from app.models.transaction import Transaction
    from app.models.prediction import Prediction
    from app.models.fraud_alert import FraudAlert
    from app.models.notification_log import NotificationLog

    # User relationships
    assert hasattr(User, "transactions")
    assert hasattr(User, "predictions")
    assert hasattr(User, "fraud_alerts")
    assert hasattr(User, "notification_logs")

    # Customer relationships - must NOT have fraud_alerts
    assert hasattr(Customer, "notification_logs")
    assert not hasattr(Customer, "fraud_alerts"), "Customer.fraud_alerts must be removed"
    assert hasattr(Customer, "login_history")
    assert hasattr(Customer, "devices")
    assert hasattr(Customer, "verifications")

    # Transaction
    assert hasattr(Transaction, "user")
    assert hasattr(Transaction, "notification_logs")
    assert hasattr(Transaction, "prediction")
    assert hasattr(Transaction, "fraud_alerts")

    # FraudAlert - must NOT have customer
    assert hasattr(FraudAlert, "transaction")
    assert hasattr(FraudAlert, "user")
    assert hasattr(FraudAlert, "notification_logs")
    assert not hasattr(FraudAlert, "customer"), "FraudAlert.customer must not exist"

    # NotificationLog
    assert hasattr(NotificationLog, "user")
    assert hasattr(NotificationLog, "customer")
    assert hasattr(NotificationLog, "transaction")
    assert hasattr(NotificationLog, "fraud_alert")

    return "All model relationships configured correctly"


check("app import + mapper config", test_import)
check("model relationship graph", test_models)

with open("verify_fix_output.txt", "w", encoding="utf-8") as f:
    f.write("\n\n".join(RESULTS))

print("\n\n".join(RESULTS))