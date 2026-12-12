from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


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

        # Demo-only receiver response simulation
    simulated_receiver_responses: dict[
        int, Literal["accepted", "declined", "pending"]
    ] = Field(default_factory=dict)