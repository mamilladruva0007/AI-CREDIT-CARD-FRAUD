from __future__ import annotations

from ml.behavior.distance_from_usual_location import (
    get_distance_from_usual_location,
)


print("=" * 60)
print("Distance From Usual Location Test")
print("=" * 60)

result = get_distance_from_usual_location(
    customer_id=1,
    transaction_lat=19.0760,
    transaction_long=72.8777,
)

print()

for key, value in result.items():
    print(f"{key}: {value}")