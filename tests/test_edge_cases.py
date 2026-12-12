
from leftoverlink.agent.graph import donation_graph



def test_invalid_donation():
    # Donation with invalid data
    test_state = {
        "food_name": "",
        "quantity": 0,
        "storage_method": "hot_held",
    }

    # Run the workflow
    result = donation_graph.invoke(test_state)

    # Check validation errors
    errors = result.get("errors", [])

    assert errors
    assert "Quantity must be greater than zero." in errors
    assert "Missing required field: food_name" in errors

    # The final AI response is generated after validation fails
    assert result.get("current_step") == "agent_response_generated"

    print("Invalid donation test passed!")
    print("Errors:", errors)
    print("Final step:", result.get("current_step"))





def test_unsafe_food():
    test_state = {
        "food_name": "Biryani",
        "quantity": 100,
        "cooked_at": "2026-12-02T09:00:00",
        "storage_method": "room_temperature",
        "storage_temperature_c": 25,
        "pickup_deadline": "2026-12-02T18:00:00",
        "donor_location": "Muzaffarabad",
    }

    result = donation_graph.invoke(test_state)

    assert result.get("safety_status") == "do_not_donate"
    assert result.get("current_step") != "donation_completed"

    print("\nUnsafe food test passed!")
    print("Safety status:", result.get("safety_status"))
    print("Safety reasons:", result.get("safety_reasons"))



def test_no_matching_receivers():
    test_state = {
        "food_name": "biryani",
        "quantity": 600,
        "cooked_at": "2026-12-02T13:00:00",
        "storage_method": "hot_held",
        "storage_temperature_c": 65,
        "pickup_deadline": "2026-12-02T18:00:00",
        "donor_location": "Muzaffarabad",
        "donor_latitude": 34.3700,
        "donor_longitude": 73.4700,
    }

    result = donation_graph.invoke(test_state)

    assert result.get("matched_receivers") == []
    assert result.get("receiver_request_status") == "no_available_receivers"

    print("\nNo matching receivers test passed!")
    print("Matched receivers:", result.get("matched_receivers"))
    print("Request status:", result.get("receiver_request_status"))



def test_all_receivers_decline():
    test_state = {
        "food_name": "biryani",
        "quantity": 200,
        "cooked_at": "2026-12-02T13:00:00",
        "storage_method": "hot_held",
        "storage_temperature_c": 65,
        "pickup_deadline": "2026-12-02T18:00:00",
        "donor_location": "Muzaffarabad",
        "donor_latitude": 34.3700,
        "donor_longitude": 73.4700,

        "simulated_receiver_responses": {
            1: "declined",
            3: "declined",
        },
    }

    result = donation_graph.invoke(test_state)

    assert result.get("receiver_request_status") == "no_available_receivers"
    assert result.get("selected_receiver") is None
    assert result.get("pickup_status") == "not_scheduled"

    print("\nAll receivers decline test passed!")
    print("Receiver responses:", result.get("receiver_responses"))
    print("Final status:", result.get("receiver_request_status"))
    print("Pickup status:", result.get("pickup_status"))



if __name__ == "__main__":
    test_invalid_donation()
    test_unsafe_food()
    test_no_matching_receivers()
    test_all_receivers_decline()    