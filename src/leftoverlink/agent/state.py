from typing import TypedDict, Optional, Literal
from typing import Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class DonationState(TypedDict, total=False):

    # Donation details
    food_name: str
    quantity: int
    cooked_at: str
    storage_method: Literal["hot_held", "refrigerated", "room_temperature", "unknown"]
    storage_temperature_c: Optional[float]
    pickup_deadline: str
    description: str
    agent_response: str

    # Location details
    donor_location: str
    donor_latitude: float
    donor_longitude: float

    # Safety assessment
    safety_status: Literal["likely_ok", "risky", "do_not_donate", "pending"]
    safety_reasons: list[str]

    # Receiver matching
    matched_receivers: list[dict]
    selected_receiver: Optional[str]

    # Receiver request tracking
    current_match_index: int
    attempted_receiver_ids: list[int]
    receiver_responses: list[dict]

    receiver_request_status: Literal[
        "not_started",
        "awaiting_response",
        "accepted",
        "declined",
        "no_available_receivers",
    ]
    receiver_response: Literal[
    "accepted",
    "declined",
    "pending",
    ]
    simulated_receiver_response: Literal[
    "accepted",
    "declined",
    "pending",
    ]
    simulated_receiver_responses: dict[int, Literal["accepted", "declined", "pending"]]

    # Real email notification (optional)
    send_email: bool
    email_status: str

    # Pickup tracking
    pickup_status: Literal[
        "not_scheduled",
        "awaiting_confirmation",
        "confirmed",
        "completed",]
    pickup_confirmed_by: str
    pickup_time: str
    handover_confirmed: bool

    # Workflow tracking
    current_step: str
    errors: list[str]
    # Conversation history for the AI agent
    messages: Annotated[list[AnyMessage], add_messages]


AgentState = DonationState
