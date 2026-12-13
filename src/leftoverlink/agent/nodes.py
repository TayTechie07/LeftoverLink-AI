from leftoverlink.agent.state import DonationState
from leftoverlink.services.safety_rules import assess_food_safety
from leftoverlink.services.email_service import send_donation_email
from leftoverlink.tools.matching import match_receivers
from leftoverlink.agent.llm import get_llm


# 1. DONATION VALIDATION
def validate_donation_node(state: DonationState) -> dict:

    errors = []

    required_fields = [
        "food_name",
        "quantity",
        "cooked_at",
        "storage_method",
        "pickup_deadline",
        "donor_location",
    ]

    # Check whether required fields are actually missing
    for field in required_fields:
        value = state.get(field)

        if value is None or (
            isinstance(value, str) and not value.strip()
        ):
            errors.append(f"Missing required field: {field}")

    # Validate quantity separately
    quantity = state.get("quantity")

    if quantity is not None and quantity != "":
        if (
            not isinstance(quantity, (int, float))
            or isinstance(quantity, bool)
        ):
            errors.append("Quantity must be a valid number.")

        elif quantity <= 0:
            errors.append("Quantity must be greater than zero.")

    # Stop the workflow if validation fails
    if errors:
        return {
            "errors": errors,
            "safety_status": "not_checked",
            "safety_reasons": [],
            "matched_receivers": [],
            "selected_receiver": None,
            "receiver_request_status": "not_started",
            "pickup_status": "not_scheduled",
            "current_step": "validation_failed",
        }

    return {
        "errors": [],
        "current_step": "validation_completed",
    }


# 2. SAFETY CHECK
def safety_check_node(state: DonationState) -> dict:

    result = assess_food_safety(
        cooked_at=state.get("cooked_at", ""),
        storage_method=state.get("storage_method", "unknown"),
        storage_temperature_c=state.get("storage_temperature_c"),
    )

    return {
        "safety_status": result["safety_status"],
        "safety_reasons": result["safety_reasons"],
        "current_step": "safety_check_completed",
    }


# 3. RECEIVER MATCHING
def match_receivers_node(state: DonationState) -> dict:

    matches = match_receivers(
        food_name=state.get("food_name", ""),
        quantity=state.get("quantity", 0),
        donor_latitude=state.get("donor_latitude", 0.0),
        donor_longitude=state.get("donor_longitude", 0.0),
    )

    return {
        "matched_receivers": matches,
        "current_step": "receiver_matching_completed",
    }


# 4. PREPARE RECEIVER REQUEST
def prepare_receiver_request_node(state: DonationState) -> dict:
    """Select the next receiver and prepare a donation request."""

    matches = state.get("matched_receivers", [])
    attempted_ids = state.get("attempted_receiver_ids", [])

    for index, receiver in enumerate(matches):

        receiver_id = receiver["receiver_id"]

        if receiver_id not in attempted_ids:

            update = {
                "selected_receiver": receiver["name"],
                "current_match_index": index,
                "attempted_receiver_ids": attempted_ids + [receiver_id],
                "receiver_request_status": "awaiting_response",
                "receiver_response": "pending",
                "pickup_status": "not_scheduled",
                "email_status": "not_requested",
                "current_step": "receiver_request_prepared",
            }

            # Send a real email only when the donor asked for it AND no
            # simulated scenario was chosen. Simulations never send email.
            if state.get("send_email") and not state.get(
                "simulated_receiver_responses"
            ):
                update["email_status"] = send_donation_email(
                    receiver_id=receiver_id,
                    receiver_name=receiver["name"],
                    donation=dict(state),
                )

            return update

    # No more receivers are available to contact
    return {
        "selected_receiver": None,
        "receiver_request_status": "no_available_receivers",
        "current_step": "no_receivers_remaining",
    }


# 5. PROCESS RECEIVER RESPONSE
def process_receiver_response_node(state: DonationState) -> dict:
    """Process the simulated receiver's individual response."""

    selected_receiver = state.get("selected_receiver")
    matches = state.get("matched_receivers", [])

    selected_receiver_id = None

    for receiver in matches:
        if receiver["name"] == selected_receiver:
            selected_receiver_id = receiver["receiver_id"]
            break

    simulated_responses = state.get(
        "simulated_receiver_responses", {}
    )

    response = simulated_responses.get(
        selected_receiver_id, "pending"
    )

    responses = list(state.get("receiver_responses", []))

    responses.append({
        "receiver": selected_receiver,
        "receiver_id": selected_receiver_id,
        "response": response,
    })

    # Receiver accepts
    if response == "accepted":
        return {
            "receiver_response": "accepted",
            "receiver_request_status": "accepted",
            "pickup_status": "awaiting_confirmation",
            "receiver_responses": responses,
            "current_step": "receiver_accepted",
        }

    # Receiver declines
    if response == "declined":
        return {
            "receiver_response": "declined",
            "receiver_request_status": "declined",
            "pickup_status": "not_scheduled",
            "receiver_responses": responses,
            "current_step": "receiver_declined",
        }

    # Receiver has not responded
    return {
        "receiver_response": "pending",
        "receiver_request_status": "awaiting_response",
        "receiver_responses": responses,
        "current_step": "waiting_for_receiver",
    }


# 6. PICKUP TRACKING
def pickup_tracking_node(state: DonationState) -> dict:
    """Track pickup confirmation and food handover."""

    if state.get("receiver_request_status") != "accepted":
        return {
            "pickup_status": "not_scheduled",
            "current_step": "pickup_not_ready",
        }

    pickup_confirmed_by = state.get("pickup_confirmed_by")
    pickup_time = state.get("pickup_time")
    handover_confirmed = state.get("handover_confirmed", False)

    # Pickup details are missing
    if not pickup_confirmed_by or not pickup_time:
        return {
            "pickup_status": "awaiting_confirmation",
            "current_step": "pickup_details_missing",
        }

    # Pickup confirmed but handover not completed
    if not handover_confirmed:
        return {
            "pickup_status": "confirmed",
            "current_step": "pickup_confirmed",
        }

    # Food handover completed in the prototype
    return {
        "pickup_status": "completed",
        "current_step": "donation_completed",
    }


# 7. FINAL RESPONSE (OLD DETERMINISTIC GRAPH)
def agent_response_node(state: DonationState) -> dict:
    """Generate a donor-friendly explanation of the workflow."""

    llm = get_llm()

    prompt = f"""
    You are LeftoverLink AI, a food rescue assistant.

    Explain the donation workflow result using only the
    information provided below.

    Donation:
    Food: {state.get("food_name")}
    Quantity: {state.get("quantity")} servings

    Validation:
    Errors: {state.get("errors", [])}

    Safety:
    Status: {state.get("safety_status")}
    Reasons: {state.get("safety_reasons", [])}

    Receiver matching:
    Results: {state.get("matched_receivers", [])}
    Selected receiver: {state.get("selected_receiver")}

    Receiver request:
    Status: {state.get("receiver_request_status")}
    Response history: {state.get("receiver_responses", [])}

    Pickup:
    Status: {state.get("pickup_status")}

    Instructions:
    - Report the exact Python safety status.
    - If safety_status is not_checked, clearly say that
      safety assessment was not performed.
    - If validation errors exist, explain those errors.
    - Never describe an unperformed safety check as successful.
    - Never call food certified safe.
    - Never invent safety procedures or temperatures.
    - Explain actual receiver responses using receiver history.
    - Distinguish simulated responses from real confirmations.
    - Never invent organizations, contact details, or actions.
    - If no receiver accepted, clearly state that no pickup
      is scheduled.
    - Use simple, friendly language.
    """

    response = llm.invoke(prompt)

    return {
        "agent_response": response.content,
        "current_step": "agent_response_generated",
    }
