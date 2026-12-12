
from datetime import datetime, timedelta

from leftoverlink.services.safety_rules import assess_food_safety


def get_recent_cooking_time(hours_ago=1):
    return (datetime.now() - timedelta(hours=hours_ago)).isoformat()


def test_hot_held_food_likely_ok():
    result = assess_food_safety(
        cooked_at=get_recent_cooking_time(),
        storage_method="hot_held",
        storage_temperature_c=65,
    )

    assert result["safety_status"] == "likely_ok"
    assert len(result["safety_reasons"]) > 0


def test_hot_held_food_below_60():
    result = assess_food_safety(
        cooked_at=get_recent_cooking_time(),
        storage_method="hot_held",
        storage_temperature_c=45,
    )

    assert result["safety_status"] == "risky"


def test_hot_held_temperature_missing():
    result = assess_food_safety(
        cooked_at=get_recent_cooking_time(),
        storage_method="hot_held",
        storage_temperature_c=None,
    )

    assert result["safety_status"] == "risky"


def test_refrigerated_food_likely_ok():
    result = assess_food_safety(
        cooked_at=get_recent_cooking_time(),
        storage_method="refrigerated",
        storage_temperature_c=4,
    )

    assert result["safety_status"] == "likely_ok"


def test_refrigerated_food_above_5():
    result = assess_food_safety(
        cooked_at=get_recent_cooking_time(),
        storage_method="refrigerated",
        storage_temperature_c=8,
    )

    assert result["safety_status"] == "risky"


def test_room_temperature_more_than_two_hours():
    result = assess_food_safety(
        cooked_at=get_recent_cooking_time(hours_ago=3),
        storage_method="room_temperature",
        storage_temperature_c=25,
    )

    assert result["safety_status"] == "do_not_donate"


def test_room_temperature_within_two_hours():
    result = assess_food_safety(
        cooked_at=get_recent_cooking_time(hours_ago=1),
        storage_method="room_temperature",
        storage_temperature_c=25,
    )

    assert result["safety_status"] == "risky"


def test_unknown_storage_method():
    result = assess_food_safety(
        cooked_at=get_recent_cooking_time(),
        storage_method="unknown",
        storage_temperature_c=None,
    )

    assert result["safety_status"] == "risky"


def test_invalid_cooking_time():
    result = assess_food_safety(
        cooked_at="invalid-date",
        storage_method="hot_held",
        storage_temperature_c=65,
    )

    assert result["safety_status"] == "risky"
    assert "Cooking time is missing or invalid." in result["safety_reasons"]


def test_future_cooking_time():
    future_time = (
        datetime.now() + timedelta(hours=2)
    ).isoformat()

    result = assess_food_safety(
        cooked_at=future_time,
        storage_method="hot_held",
        storage_temperature_c=65,
    )

    assert result["safety_status"] == "risky"
    assert "Cooking time cannot be in the future." in result["safety_reasons"]
