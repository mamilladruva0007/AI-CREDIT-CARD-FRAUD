from dataclasses import dataclass


@dataclass
class RiskResult:
    risk_score: float
    risk_level: str
    color: str
    action: str
    fraud_probability: float
    decision: str
    is_fraud: bool
    is_suspicious: bool
    random_forest_score: float
    river_anomaly_score: float


class RiskService:

    @staticmethod
    def calculate_risk(
        fraud_probability: float,
        decision: str | None = None,
        random_forest_score: float | None = None,
        river_anomaly_score: float | None = None,
    ) -> RiskResult:

        score = round(
            float(fraud_probability) * 100,
            2,
        )

        if decision is None:

            if score >= 70:
                decision = "FRAUD"

            elif score >= 40:
                decision = "SUSPICIOUS"

            else:
                decision = "LEGITIMATE"

        decision = decision.upper()

        if decision == "FRAUD":

            if score >= 90:
                risk_level = "CRITICAL"
                color = "red"
                action = "Block transaction immediately"

            else:
                risk_level = "HIGH"
                color = "orange"
                action = "Require manual verification"

            is_fraud = True
            is_suspicious = False

        elif decision == "SUSPICIOUS":

            risk_level = "MEDIUM"
            color = "yellow"
            action = "Monitor transaction and require verification"

            is_fraud = False
            is_suspicious = True

        else:

            risk_level = "LOW"
            color = "green"
            action = "Approve transaction"

            is_fraud = False
            is_suspicious = False

        return RiskResult(
            risk_score=score,
            risk_level=risk_level,
            color=color,
            action=action,
            fraud_probability=float(
                fraud_probability
            ),
            decision=decision,
            is_fraud=is_fraud,
            is_suspicious=is_suspicious,
            random_forest_score=(
                float(random_forest_score)
                if random_forest_score is not None
                else 0.0
            ),
            river_anomaly_score=(
                float(river_anomaly_score)
                if river_anomaly_score is not None
                else 0.0
            ),
        )

    @staticmethod
    def calculate_from_decision_engine(
        decision_result: dict,
    ) -> RiskResult:

        final_risk_score = float(
            decision_result.get(
                "final_risk_score",
                0.0,
            )
        )

        decision = decision_result.get(
            "decision",
            "LEGITIMATE",
        )

        random_forest_score = float(
            decision_result.get(
                "random_forest_score",
                0.0,
            )
        )

        river_anomaly_score = float(
            decision_result.get(
                "river_anomaly_score",
                0.0,
            )
        )

        return RiskService.calculate_risk(
            fraud_probability=final_risk_score,
            decision=decision,
            random_forest_score=random_forest_score,
            river_anomaly_score=river_anomaly_score,
        )

    @staticmethod
    def is_high_risk(
        score: float,
    ) -> bool:

        return float(score) >= 70

    @staticmethod
    def is_medium_risk(
        score: float,
    ) -> bool:

        return 40 <= float(score) < 70

    @staticmethod
    def is_low_risk(
        score: float,
    ) -> bool:

        return float(score) < 40

    @staticmethod
    def is_critical_risk(
        score: float,
    ) -> bool:

        return float(score) >= 90