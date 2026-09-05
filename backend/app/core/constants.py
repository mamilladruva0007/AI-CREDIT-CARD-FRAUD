from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    ANALYST = "analyst"


class TransactionSource(str, Enum):
    MANUAL = "manual"
    CSV = "csv"
    REALTIME = "realtime"
    API = "api"


class TransactionStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class FraudPrediction(str, Enum):
    LEGITIMATE = "legitimate"
    FRAUD = "fraud"


class RiskLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class AlertSeverity(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class AlertType(str, Enum):
    FRAUD = "Fraud"
    ANOMALY = "Anomaly"
    HIGH_RISK = "High Risk"
    SUSPICIOUS_LOCATION = "Suspicious Location"
    VELOCITY = "Velocity"
    CARD_TESTING = "Card Testing"


class CSVProcessingStatus(str, Enum):
    PENDING = "Pending"
    PROCESSING = "Processing"
    COMPLETED = "Completed"
    FAILED = "Failed"


class ReportType(str, Enum):
    TRANSACTION = "Transaction"
    FRAUD = "Fraud"
    USER = "User"
    ACTIVITY = "Activity"
    EXECUTIVE = "Executive"


class ReportFormat(str, Enum):
    PDF = "pdf"
    CSV = "csv"
    EXCEL = "xlsx"


class ModelName(str, Enum):
    RANDOM_FOREST = "Random Forest"
    ISOLATION_FOREST = "Isolation Forest"


class Currency(str, Enum):
    INR = "INR"
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"


class NotificationType(str, Enum):
    SUCCESS = "success"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

MAX_CSV_FILE_SIZE = 10 * 1024 * 1024
MAX_UPLOAD_ROWS = 100000

PASSWORD_MIN_LENGTH = 8

SUPPORTED_FILE_TYPES = {
    ".csv",
}

SUPPORTED_REPORT_FORMATS = {
    "pdf",
    "csv",
    "xlsx",
}
