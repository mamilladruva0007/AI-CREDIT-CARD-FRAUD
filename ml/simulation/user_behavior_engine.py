def compare_behavior(transaction: dict, profile: dict) -> dict:
    amount = float(transaction.get("amount", 0))
    deviation = amount / max(float(profile.get("avg_amount", 1)), 1)
    return {"deviation_ratio": round(deviation, 2), "behavioral_risk": min(deviation / 10, 1)}
