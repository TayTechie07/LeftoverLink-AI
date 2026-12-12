
from typing import Literal

from langgraph.graph import StateGraph, START, END

from leftoverlink.agent.state import DonationState
from leftoverlink.agent.nodes import (
    validate_donation_node,
    safety_check_node,
    match_receivers_node,
    prepare_receiver_request_node,
    process_receiver_response_node,
    pickup_tracking_node,
    agent_response_node,
)


# Decide what happens after donation validation
def route_after_validation(
    state: DonationState,
) -> Literal["continue", "stop"]:

    if state.get("errors"):
        return "stop"

    return "continue"


# Decide what happens after the food safety check
def route_after_safety(
    state: DonationState,
) -> Literal["match", "review", "stop"]:

    status = state.get("safety_status")

    if status == "likely_ok":
        return "match"

    if status == "risky":
        return "review"

    return "stop"


# Decide what happens after preparing a receiver request
def route_after_preparation(
    state: DonationState,
) -> Literal["process", "stop"]:

    status = state.get("receiver_request_status")

    if status == "no_available_receivers":
        return "stop"

    return "process"


# Decide what happens after receiving a receiver's response
def route_after_receiver_response(
    state: DonationState,
) -> Literal["accepted", "retry", "wait"]:

    status = state.get("receiver_request_status")

    if status == "accepted":
        return "accepted"

    if status == "declined":
        return "retry"

    return "wait"


# Create the graph
builder = StateGraph(DonationState)


# Register all nodes FIRST
builder.add_node("validate_donation", validate_donation_node)
builder.add_node("safety_check", safety_check_node)
builder.add_node("match_receivers", match_receivers_node)
builder.add_node("prepare_receiver_request", prepare_receiver_request_node)
builder.add_node("process_receiver_response", process_receiver_response_node)
builder.add_node("pickup_tracking", pickup_tracking_node)
builder.add_node("agent_response", agent_response_node)


# Connect START to donation validation
builder.add_edge(START, "validate_donation")


# Route after validation
builder.add_conditional_edges(
    "validate_donation",
    route_after_validation,
    {
        "continue": "safety_check",
        "stop": "agent_response",
    },
)


# Route after food safety assessment
builder.add_conditional_edges(
    "safety_check",
    route_after_safety,
    {
        "match": "match_receivers",
        "review": "agent_response",
        "stop": "agent_response",
    },
)


# After matching, prepare the first receiver request
builder.add_edge("match_receivers", "prepare_receiver_request")


# Check whether a receiver is available before processing the request
builder.add_conditional_edges(
    "prepare_receiver_request",
    route_after_preparation,
    {
        "process": "process_receiver_response",
        "stop": "agent_response",
    },
)


# Decide what happens after the receiver responds
builder.add_conditional_edges(
    "process_receiver_response",
    route_after_receiver_response,
    {
        "accepted": "pickup_tracking",
        "retry": "prepare_receiver_request",
        "wait": "agent_response",
    },
)

# Finish pickup tracking
builder.add_edge("pickup_tracking", "agent_response")
builder.add_edge("agent_response", END)

# Compile the graph
donation_graph = builder.compile()
