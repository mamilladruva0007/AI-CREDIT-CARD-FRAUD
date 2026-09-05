from __future__ import annotations

import random
from datetime import datetime


def generate_transaction() -> dict:
    return {
        "merchant": random.choice(["Metro Store", "CloudMart", "QuickFuel", "CryptoHub"]),
        "category": random.choice(["groceries", "fuel", "electronics", "crypto"]),
        "amount": round(random.lognormvariate(5, 1), 2),
        "currency": "USD",
        "location": random.choice(["New York", "Chicago", "foreign", "unknown"]),
        "card_last4": str(random.randint(1000, 9999)),
        "occurred_at": datetime.utcnow().isoformat(),
    }
