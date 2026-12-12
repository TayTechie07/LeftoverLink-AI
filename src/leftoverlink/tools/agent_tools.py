
from langchain.tools import tool
from typing import Literal

from leftoverlink.services.safety_rules import assess_food_safety
from leftoverlink.tools.matching import match_receivers


@tool
def food_safety_tool(
    cooked_at: str,
    storage_method: Literal[
    "hot_held",
    "refrigerated",
    "room_temperature",
    "unknown",
],
    storage_temperature_c: float | None = None,
) -> dict:
    """
Assess food storage conditions.

The cooked_at value must use ISO 8601 format:
YYYY-MM-DDTHH:MM:SS

The storage_method must be exactly one of:
hot_held, refrigerated, room_temperature, unknown.

Use this tool to assess reported food storage conditions.
"""

    result = assess_food_safety(
        cooked_at=cooked_at,
        storage_method=storage_method,
        storage_temperature_c=storage_temperature_c,
    )

    return result

@tool
def receiver_matching_tool(
    food_name: str,
    quantity: int,
    donor_latitude: float,
    donor_longitude: float,
) -> list[dict]:
    """
    Find suitable NGOs, shelters, and community kitchens
    for a food donation.

    Use this tool when a donation has passed food safety
    assessment and suitable receivers need to be found.

    Inputs:
    - food_name: Type of donated food, e.g. biryani.
    - quantity: Number of servings available.
    - donor_latitude: Donor's latitude.
    - donor_longitude: Donor's longitude.

    Returns up to three suitable receivers, ranked
    by distance from the donor.
    """

    return match_receivers(
        food_name=food_name,
        quantity=quantity,
        donor_latitude=donor_latitude,
        donor_longitude=donor_longitude,
    )