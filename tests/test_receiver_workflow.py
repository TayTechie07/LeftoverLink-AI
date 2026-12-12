
from leftoverlink.agent.graph import donation_graph
from leftoverlink.tools.matching import match_receivers


def test_receiver_matching():
    matches = match_receivers(
        food_name="biryani",
        quantity=200,
        donor_latitude=34.3700,
        donor_longitude=73.4700,
    )

    assert len(matches) > 0
    assert matches[0]["name"] == "Community Kitchen A"


def test_receiver_acceptance_and_pickup():
    test_state = {
        "food_name": "biryani",
        "quantity": 200,
        "cooked_at": "2026-12-06T10:00:00",
        "storage_method": "hot_held",
        "storage_temperature_c": 65,
        "pickup_deadline": "2026-12-06T23:00:00",
        "donor_location": "Muzaffarabad",
        "donor_latitude": 34.3700,
        "donor_longitude": 73.4700,
        "simulated_receiver_responses": {
            1: "declined",
            3: "accepted",
        },
        "pickup_confirmed_by": "Community Center C",
        "pickup_time": "2026-12-06T20:00:00",
        "handover_confirmed": True,
    }

    result = donation_graph.invoke(test_state)

    # Check receiver acceptance
    assert result.get("receiver_request_status") == "accepted"
    assert result.get("selected_receiver") == "Community Center C"

    # Check receiver response history
    history = result.get("receiver_responses", [])

    assert len(history) == 2
    assert history[0]["response"] == "declined"
    assert history[1]["response"] == "accepted"

    # Check pickup completion
    assert result.get("pickup_status") == "completed"


if __name__ == "__main__":
    test_receiver_matching()
    test_receiver_acceptance_and_pickup()
