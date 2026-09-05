from pydantic import BaseModel


class ReportSummaryResponse(BaseModel):

    transactions: int

    fraud_cases: int

    safe_transactions: int

    reports: int

    transaction_reports: int

    prediction_reports: int

    fraud_alert_reports: int