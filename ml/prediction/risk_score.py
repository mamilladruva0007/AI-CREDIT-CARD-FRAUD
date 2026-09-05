from __future__ import annotations


def calculate_risk_score(
    fraud_probability: float,
    anomaly_score: float,
    amount: float,
) -> float:
    amount_component = min(
        max(amount, 0) / 5000,
        1,
    ) * 25

    risk_score = (
        (fraud_probability * 50)
        + (anomaly_score * 25)
        + amount_component
    )

    return round(
        min(max(risk_score, 0), 100),
        2,
    )