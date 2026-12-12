
import json
import math
from pathlib import Path


# Locate the receiver data file
PROJECT_ROOT = Path(__file__).resolve().parents[3]
RECEIVERS_FILE = PROJECT_ROOT / "data" / "receivers.json"


def load_receivers() -> list[dict]:
    """Load receiver records from the JSON file."""

    with open(RECEIVERS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:
    """Calculate distance between two coordinates in kilometers."""

    earth_radius = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def match_receivers(
    food_name: str,
    quantity: int,
    donor_latitude: float,
    donor_longitude: float,
) -> list[dict]:
    """Find and rank suitable receivers."""

    receivers = load_receivers()
    matches = []

    food_name = food_name.lower()

    for receiver in receivers:

        # Skip unavailable receivers
        if not receiver["available"]:
            continue

        # Check food compatibility
        accepted_foods = receiver["accepted_food_types"]

        compatible = (
            food_name in accepted_foods
            or "cooked_meals" in accepted_foods
        )

        if not compatible:
            continue

        # Check receiver capacity
        if receiver["capacity_servings"] < quantity:
            continue

        # Calculate distance
        distance = calculate_distance(
            donor_latitude,
            donor_longitude,
            receiver["latitude"],
            receiver["longitude"],
        )

        # Create a match record
        matches.append({
            "receiver_id": receiver["id"],
            "name": receiver["name"],
            "distance_km": round(distance, 2),
            "capacity_servings": receiver["capacity_servings"],
            "reason": (
                "Accepts this food type, has sufficient capacity, "
                "and is available."
            ),
        })

    # Closest suitable receivers first
    matches.sort(key=lambda receiver: receiver["distance_km"])

    return matches[:3]
