
from fastapi import APIRouter

from leftoverlink.schemas.donation import DonationInput
from leftoverlink.agent.agent_graph import agent_graph


router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "success",
        "message": "LeftoverLink API is running!"
    }


@router.post("/donations/validate", status_code=201)
def validate_donation(donation: DonationInput):
    return {
        "status": "success",
        "message": "Donation data received successfully!",
        "donation": donation.model_dump(mode="json")
    }

@router.post("/donations/process")
def process_donation(donation: DonationInput):

    donation_data = donation.model_dump(mode="python")
    print("SIMULATED RESPONSES:", donation_data.get("simulated_receiver_responses"))

    result = agent_graph.invoke(donation_data)

    return {
        "status": "success",
        "message": "Donation workflow processed successfully!",
        "food_name": result.get("food_name"),
        "safety_status": result.get("safety_status"),
        "safety_reasons": result.get("safety_reasons", []),
        "matched_receivers": result.get("matched_receivers", []),
        "selected_receiver": result.get("selected_receiver"),
        "receiver_request_status": result.get("receiver_request_status"),
        "receiver_responses": result.get("receiver_responses", []),
        "pickup_status": result.get("pickup_status"),
        "email_status": result.get("email_status"),
        "agent_response": result.get("agent_response"),
    }
