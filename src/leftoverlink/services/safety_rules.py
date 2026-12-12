
from datetime import datetime, timezone, timedelta


def assess_food_safety(
    cooked_at: str,
    storage_method: str,
    storage_temperature_c: float | None,
) -> dict:

    reasons = []
    status = "risky"

    # Convert the cooking time into a datetime object
    try:
        cooking_time = datetime.fromisoformat(cooked_at)

        # Use the current time for comparison
        current_time = datetime.now()

        # Handle timezone-aware dates
        if cooking_time.tzinfo is not None:
            current_time = datetime.now(timezone.utc)

            if cooking_time.utcoffset() is not None:
                cooking_time = cooking_time.astimezone(timezone.utc)

        elapsed_time = current_time - cooking_time

    except (ValueError, TypeError):
        return {
            "safety_status": "risky",
            "safety_reasons": ["Cooking time is missing or invalid."]
        }

    # Future cooking time is invalid
    if elapsed_time < timedelta(0):
        return {
            "safety_status": "risky",
            "safety_reasons": ["Cooking time cannot be in the future."]
        }

    # Rule 1: Room temperature
    if storage_method == "room_temperature":

        if elapsed_time > timedelta(hours=2):
            status = "do_not_donate"
            reasons.append(
                "Food has been at room temperature for more than 2 hours."
            )
        else:
            reasons.append(
                "Food has been at room temperature. Manual safety review required."
            )

    # Rule 2: Hot-held food
    elif storage_method == "hot_held":

        if storage_temperature_c is None:
            reasons.append("Hot-holding temperature has not been verified.")

        elif storage_temperature_c < 60:
            reasons.append(
                "Reported holding temperature is below 60°C."
            )

        else:
            status = "likely_ok"
            reasons.append(
                "Reported holding temperature is at least 60°C. Verify with a thermometer."
            )

    # Rule 3: Refrigerated food
    elif storage_method == "refrigerated":

        if storage_temperature_c is None:
            reasons.append("Refrigeration temperature has not been verified.")

        elif storage_temperature_c > 5:
            reasons.append(
                "Reported refrigeration temperature is above 5°C. Review required."
            )

        else:
            status = "likely_ok"
            reasons.append(
                "Reported refrigeration temperature is at or below 5°C. Verify storage history."
            )

    # Rule 4: Unknown storage
    else:
        reasons.append(
            "Storage conditions are unknown. Manual safety review required."
        )

    return {
        "safety_status": status,
        "safety_reasons": reasons
    }
