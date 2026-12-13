from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, model_validator


def _as_utc(value: datetime) -> datetime:
    """Treat naive datetimes as UTC so they can be compared safely."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


class DonationInput(BaseModel):

    food_name: str = Field(min_length=2, description="Name of the surplus food")

    quantity: int = Field(gt=0, description="Number of servings available")

    cooked_at: datetime = Field(description="Date and time when food was cooked")

    storage_method: Literal[
        "hot_held",
        "refrigerated",
        "room_temperature",
        "unknown",
    ]
    storage_temperature_c: float | None = None
    pickup_deadline: datetime

    donor_location: str = Field(min_length=2)
    donor_latitude: float = Field(description="Latitude of the donor's location")
    donor_longitude: float = Field(description="Longitude of the donor's location")

    description: str = Field(default="")

    # Ask the backend to send a real email to the selected receiver (demo)
    send_email: bool = False

    # Demo-only receiver response simulation
    simulated_receiver_responses: dict[
        int, Literal["accepted", "declined", "pending"]
    ] = Field(default_factory=dict)

    @model_validator(mode="after")
    def check_pickup_deadline_after_cooking(self):
        if _as_utc(self.pickup_deadline) <= _as_utc(self.cooked_at):
            raise ValueError(
                "Pickup deadline must be after the time the food was cooked."
            )
        return self
