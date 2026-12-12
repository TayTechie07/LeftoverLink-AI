
from datetime import datetime

from leftoverlink.agent.agent_graph import agent_graph


def test_agent_skips_matching_for_risky_food():

    test_state = {
        "food_name": "biryani",
        "quantity": 200,
        "cooked_at": datetime.now().isoformat(),
        "storage_method": "hot_held",
        "storage_temperature_c": 45,
        "pickup_deadline": "2026-12-07T23:00:00",
        "donor_location": "Muzaffarabad",
        "donor_latitude": 34.3700,
        "donor_longitude": 73.4700,
    }

    result = agent_graph.invoke(test_state)

    # Safety assessment must be performed
    assert result.get("safety_status") == "risky"

    # Matching must not happen for risky food
    assert result.get("matched_receivers", []) == []

    # No receiver should be selected
    assert result.get("selected_receiver") is None

    # Pickup must not be scheduled
    assert result.get("pickup_status") in (None, "not_scheduled")
    # Final response must be generated
    assert result.get("current_step") == "agent_response_generated"


def test_agent_matches_receivers_for_likely_safe_food():
    test_state = {
        "food_name": "biryani",
        "quantity": 200,
        "cooked_at": datetime.now().isoformat(),
        "storage_method": "hot_held",
        "storage_temperature_c": 65,
        "pickup_deadline": "2026-12-07T23:00:00",
        "donor_location": "Muzaffarabad",
        "donor_latitude": 34.3700,
        "donor_longitude": 73.4700,
        "simulated_receiver_responses": {
            1: "accepted"
        },
    }

    result = agent_graph.invoke(test_state)

    assert result.get("safety_status") == "likely_ok"
    assert len(result.get("matched_receivers", [])) > 0
    assert result.get("selected_receiver") == "Community Kitchen A"
    assert result.get("receiver_request_status") == "accepted"


def test_agent_retries_when_first_receiver_declines():
    test_state = {
        "food_name": "biryani",
        "quantity": 200,
        "cooked_at": datetime.now().isoformat(),
        "storage_method": "hot_held",
        "storage_temperature_c": 65,
        "pickup_deadline": "2026-12-07T23:00:00",
        "donor_location": "Muzaffarabad",
        "donor_latitude": 34.3700,
        "donor_longitude": 73.4700,
        "simulated_receiver_responses": {
            1: "declined",
            3: "accepted",
        },
    }

    result = agent_graph.invoke(test_state)

    history = result.get("receiver_responses", [])

    assert result.get("safety_status") == "likely_ok"
    assert len(history) == 2
    assert history[0]["response"] == "declined"
    assert history[1]["response"] == "accepted"
    assert result.get("selected_receiver") == "Community Center C"
    assert result.get("receiver_request_status") == "accepted"


def test_agent_handles_all_receivers_declining():
    test_state = {
        "food_name": "biryani",
        "quantity": 200,
        "cooked_at": datetime.now().isoformat(),
        "storage_method": "hot_held",
        "storage_temperature_c": 65,
        "pickup_deadline": "2026-12-07T23:00:00",
        "donor_location": "Muzaffarabad",
        "donor_latitude": 34.3700,
        "donor_longitude": 73.4700,
        "simulated_receiver_responses": {
            1: "declined",
            3: "declined",
        },
    }

    result = agent_graph.invoke(test_state)

    history = result.get("receiver_responses", [])

    assert result.get("safety_status") == "likely_ok"
    assert len(history) == 2
    assert all(item["response"] == "declined" for item in history)
    assert result.get("selected_receiver") is None
    assert result.get("receiver_request_status") == "no_available_receivers"
    assert result.get("pickup_status") == "not_scheduled"
