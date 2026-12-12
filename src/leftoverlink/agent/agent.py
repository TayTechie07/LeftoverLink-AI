
import json

from langchain_core.messages import ToolMessage

from leftoverlink.agent.llm import get_llm

from leftoverlink.tools.agent_tools import (
    food_safety_tool,
    receiver_matching_tool,
)


# Initialize the LLM
llm = get_llm()


# Give the LLM access to both tools
tools = [
    food_safety_tool,
    receiver_matching_tool,
]

llm_with_tools = llm.bind_tools(tools)


if __name__ == "__main__":

    prompt = """
    A donor has 200 servings of biryani.

    The food was cooked on December 2, 2026,
    at 1 PM and kept hot-held at 65 degrees Celsius.

    Donor location:
    Latitude: 34.3700
    Longitude: 73.4700

    First, assess food safety using food_safety_tool.

    Only if the safety result is likely_ok,
    call receiver_matching_tool.

    If the result is risky or do_not_donate,
    do not search for receivers.
    """

    # Store conversation history
    messages = [prompt]

    # Map tool names to actual Python tools
    tool_map = {
        tool.name: tool for tool in tools
    }

    # Track the actual safety result
    safety_status = None

    # Allow multiple rounds of tool calling
    for step in range(5):

        # Ask the LLM what to do next
        response = llm_with_tools.invoke(messages)

        # Save LLM response
        messages.append(response)

        # Stop if no more tools are requested
        if not response.tool_calls:
            break

        # Execute requested tools
        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            print(f"\nExecuting: {tool_name}")

            # Enforce deterministic safety gate
            if tool_name == "receiver_matching_tool":

                if safety_status != "likely_ok":

                    print(
                        "Matching blocked: "
                        "food safety not approved."
                    )

                    result = {
                        "error": (
                            "Receiver matching is not allowed."
                        ),
                        "safety_status": safety_status,
                    }

                    messages.append(
                        ToolMessage(
                            content=json.dumps(result),
                            tool_call_id=tool_call["id"],
                        )
                    )

                    continue

            # Execute the requested tool
            result = tool_map[tool_name].invoke(tool_args)

            print("Tool result:", result)

            # Save the actual safety assessment
            if tool_name == "food_safety_tool":
                safety_status = result["safety_status"]

            # Send tool result back to the LLM
            messages.append(
                ToolMessage(
                    content=json.dumps(result),
                    tool_call_id=tool_call["id"],
                )
            )

    # Display final response
    else:
        print("\nMaximum tool-calling steps reached.")

    print("\nFinal LLM Response:")
    print(response.content)
