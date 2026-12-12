
import json

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from leftoverlink.agent.llm import get_llm

from leftoverlink.tools.agent_tools import (
    food_safety_tool,
    receiver_matching_tool,
)


llm = get_llm()

# Separate tools to enforce the safety-first workflow
safety_tools = [food_safety_tool]
matching_tools = [receiver_matching_tool]

safety_llm = llm.bind_tools(safety_tools)
matching_llm = llm.bind_tools(matching_tools)


# ----------------------------------
# 1. SAFETY AGENT
# ----------------------------------

def safety_agent_node(state: dict) -> dict:

    system_message = SystemMessage(
        content="""
        You are the LeftoverLink food safety agent.

        Your task is to assess the reported food storage
        conditions using the food_safety_tool.

        Always call the food_safety_tool.
        Do not make your own safety decision.
        Do not invent missing information.
        """
    )

    donation_details = HumanMessage(
        content=f"""
        Assess this donation:

        Food: {state.get("food_name")}
        Quantity: {state.get("quantity")}
        Cooked at: {state.get("cooked_at")}
        Storage method: {state.get("storage_method")}
        Storage temperature: {state.get("storage_temperature_c")}
        """
    )

    response = safety_llm.invoke(
        [system_message, donation_details]
    )

    return {"messages": [response]}


# ----------------------------------
# 2. CAPTURE SAFETY RESULT
# ----------------------------------

def capture_safety_result_node(state: dict) -> dict:

    for message in reversed(state.get("messages", [])):

        if isinstance(message, ToolMessage):

            if message.name != "food_safety_tool":
                continue

            try:
                result = json.loads(message.content)

                return {
                    "safety_status": result["safety_status"],
                    "safety_reasons": result.get(
                        "safety_reasons", []
                    ),
                    "current_step": "safety_check_completed",
                }

            except (TypeError, ValueError, KeyError):
                break

    return {
        "safety_status": "pending",
        "current_step": "safety_result_missing",
    }


# ----------------------------------
# 3. MATCHING AGENT
# ----------------------------------

def matching_agent_node(state: dict) -> dict:

    system_message = SystemMessage(
        content="""
        You are the LeftoverLink receiver matching agent.

        Find suitable receivers using receiver_matching_tool.

        Always call the receiver_matching_tool.

        Use only the donation details provided.
        Do not invent receiver information.
        """
    )

    donation_details = HumanMessage(
        content=f"""
        Find receivers for this donation:

        Food: {state.get("food_name")}
        Quantity: {state.get("quantity")}
        Donor latitude: {state.get("donor_latitude")}
        Donor longitude: {state.get("donor_longitude")}

        Safety status: {state.get("safety_status")}
        """
    )

    response = matching_llm.invoke(
        [system_message, donation_details]
    )

    return {"messages": [response]}


# ----------------------------------
# 4. CAPTURE MATCHING RESULTS
# ----------------------------------

def capture_matching_result_node(state: dict) -> dict:

    for message in reversed(state.get("messages", [])):

        if isinstance(message, ToolMessage):

            if message.name != "receiver_matching_tool":
                continue

            try:
                matches = json.loads(message.content)

                return {
                    "matched_receivers": matches,
                    "current_step": "receiver_matching_completed",
                }

            except (TypeError, ValueError):
                break

    return {
        "matched_receivers": [],
        "current_step": "receiver_matching_failed",
    }


#
# ----------------------------------
# 5. FINAL RESPONSE AGENT
# ----------------------------------

def final_response_node(state: dict) -> dict:

    system_message = SystemMessage(
        content="""
        You are LeftoverLink AI, a concise food rescue assistant.

        Explain the donation workflow in simple, friendly language.

        Use exactly these four headings:

        ## 1. Safety Check
        - State the exact Python safety status.
        - Give the main safety reason.
        - If a safety reason says to verify something,
  explicitly mention that verification is recommended.
- Never say manual review is not required unless
  the Python tool explicitly confirms this.

        ## 2. Receiver Matching
        - Briefly mention suitable matched receivers.
        - Do not confuse matched receivers with accepted donations.

        ## 3. Receiver Response
        - State the actual receiver responses.
        - Clearly distinguish pending, accepted, and declined.
        - If no receiver accepted, say so.

        ## 4. Next Step
        - Explain the current pickup status.
        - If no receiver accepted or the response is pending,
          clearly state that pickup is not confirmed.

        Important rules:
        - Keep the complete explanation under 120 words.
        - Use short bullet points.
        - Do not generate tables.
        - Use only the supplied Python results.
        - Never invent safety reasons, receivers, distances,
          responses, or pickup confirmations.
        - Never describe food as certified safe.
        - Clearly distinguish simulated responses from real confirmations.
        - If matching was skipped, say so.
        - If validation errors exist, mention them.
        - Do not invent food-safety advice or corrective actions.
        """
    )

    donation_context = HumanMessage(
        content=f"""
        Donation details:
        Food: {state.get("food_name")}
        Quantity: {state.get("quantity")}

        Safety status: {state.get("safety_status")}
        Safety reasons: {state.get("safety_reasons", [])}

        Matched receivers: {state.get("matched_receivers", [])}

        Receiver request status:
        {state.get("receiver_request_status", "not_started")}

        Receiver response history:
        {state.get("receiver_responses", [])}

        Selected receiver: {state.get("selected_receiver")}

        Pickup status: {state.get("pickup_status", "not_scheduled")}

        Validation errors: {state.get("errors", [])}
        """
    )

    response = llm.invoke(
        [system_message, donation_context]
    )

    return {
        "messages": [response],
        "agent_response": response.content,
        "current_step": "agent_response_generated",
    }
