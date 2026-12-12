
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from leftoverlink.agent.state import DonationState

from leftoverlink.agent.agent_nodes import (
    safety_agent_node,
    matching_agent_node,
    capture_safety_result_node,
    capture_matching_result_node,
    final_response_node,
    safety_tools,
    matching_tools,
)

from leftoverlink.agent.nodes import (
    validate_donation_node,
    prepare_receiver_request_node,
    process_receiver_response_node,
    pickup_tracking_node,
)


# ----------------------------------
# ROUTING FUNCTIONS
# ----------------------------------

def route_after_validation(
    state: DonationState,
) -> Literal["continue", "stop"]:

    if state.get("errors"):
        return "stop"

    return "continue"


def route_after_safety(
    state: DonationState,
) -> Literal["match", "stop"]:

    if state.get("safety_status") == "likely_ok":
        return "match"

    return "stop"


def route_after_matching(
    state: DonationState,
) -> Literal["continue", "stop"]:

    if state.get("matched_receivers"):
        return "continue"

    return "stop"


def route_after_preparation(
    state: DonationState,
) -> Literal["process", "stop"]:

    if state.get("receiver_request_status") == "no_available_receivers":
        return "stop"

    return "process"


def route_after_receiver_response(
    state: DonationState,
) -> Literal["accepted", "retry", "wait"]:

    status = state.get("receiver_request_status")

    if status == "accepted":
        return "accepted"

    if status == "declined":
        return "retry"

    return "wait"


# ----------------------------------
# CREATE SHARED STATE GRAPH
# ----------------------------------

builder = StateGraph(DonationState)


# ----------------------------------
# REGISTER NODES
# ----------------------------------

builder.add_node("validate_donation", validate_donation_node)

# AI safety agent and its Python tool
builder.add_node("safety_agent", safety_agent_node)
builder.add_node("safety_tools", ToolNode(safety_tools))
builder.add_node("capture_safety", capture_safety_result_node)

# AI matching agent and its Python tool
builder.add_node("matching_agent", matching_agent_node)
builder.add_node("matching_tools", ToolNode(matching_tools))
builder.add_node("capture_matching", capture_matching_result_node)

# Existing donation lifecycle
builder.add_node("prepare_receiver_request", prepare_receiver_request_node)
builder.add_node("process_receiver_response", process_receiver_response_node)
builder.add_node("pickup_tracking", pickup_tracking_node)

# Final AI response
builder.add_node("final_response", final_response_node)


# ----------------------------------
# DONATION VALIDATION
# ----------------------------------

builder.add_edge(START, "validate_donation")

builder.add_conditional_edges(
    "validate_donation",
    route_after_validation,
    {
        "continue": "safety_agent",
        "stop": "final_response",
    },
)


# ----------------------------------
# SAFETY AGENT TOOL CALLING
# ----------------------------------

builder.add_conditional_edges(
    "safety_agent",
    tools_condition,
    {
        "tools": "safety_tools",
        END: "final_response",
    },
)

builder.add_edge("safety_tools", "capture_safety")


# Only proceed when Python confirms likely_ok
builder.add_conditional_edges(
    "capture_safety",
    route_after_safety,
    {
        "match": "matching_agent",
        "stop": "final_response",
    },
)


# ----------------------------------
# RECEIVER MATCHING AGENT
# ----------------------------------

builder.add_conditional_edges(
    "matching_agent",
    tools_condition,
    {
        "tools": "matching_tools",
        END: "final_response",
    },
)

builder.add_edge("matching_tools", "capture_matching")


builder.add_conditional_edges(
    "capture_matching",
    route_after_matching,
    {
        "continue": "prepare_receiver_request",
        "stop": "final_response",
    },
)


# ----------------------------------
# RECEIVER ACCEPTANCE / REJECTION
# ----------------------------------

builder.add_conditional_edges(
    "prepare_receiver_request",
    route_after_preparation,
    {
        "process": "process_receiver_response",
        "stop": "final_response",
    },
)

builder.add_conditional_edges(
    "process_receiver_response",
    route_after_receiver_response,
    {
        "accepted": "pickup_tracking",
        "retry": "prepare_receiver_request",
        "wait": "final_response",
    },
)


# ----------------------------------
# PICKUP TRACKING
# ----------------------------------

builder.add_edge("pickup_tracking", "final_response")


# ----------------------------------
# FINAL RESPONSE
# ----------------------------------

builder.add_edge("final_response", END)


# Compile the integrated agentic workflow
agent_graph = builder.compile()
