"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as format_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """LangGraph state: only the conversation. Everything else is derived when we return the result."""
    conversation: list[types.Content]


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Get tools once at the start
    tools = await list_tools(session)
    
    # Track metadata outside the graph state (for building steps and tool_results)
    # LangGraph state only holds the conversation; we extract everything else after the graph runs
    metadata = {
        "ai_results": [],  # list of dicts from call_model()
        "tool_calls_and_results": [],  # list of (tool_name, result_or_exception, seconds)
    }
    
    async def model_step(state: AgentState) -> dict:
        """Call the AI model with the conversation and tools."""
        conversation = state["conversation"]
        result = await call_model(conversation, tools)
        metadata["ai_results"].append(result)
        return {"conversation": conversation + [result["content"]]}
    
    async def tool_step(state: AgentState) -> dict:
        """Call the tools the model requested, and build the reply message."""
        conversation = state["conversation"]
        
        # The last message is from the model and contains the tool calls
        last_model_message = conversation[-1]
        tool_calls = [part.function_call for part in last_model_message.parts if part.function_call]
        
        # Call each tool
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                metadata["tool_calls_and_results"].append((call.name, result, time.time() - start))
            except Exception as e:
                calls_and_results.append((call, e))
                metadata["tool_calls_and_results"].append((call.name, e, time.time() - start))
        
        # Build the tool reply message
        reply_message = tool_reply(calls_and_results)
        return {"conversation": conversation + [reply_message]}
    
    def should_continue(state: AgentState) -> str:
        """Route to tools if the model asked for them and we haven't hit the limit, else END."""
        conversation = state["conversation"]
        
        # Count AI calls (messages with role="model")
        ai_calls = sum(1 for msg in conversation if msg.role == "model")
        
        # Check the last model message for tool calls
        last_model_message = conversation[-1]
        has_tool_calls = any(part.function_call for part in last_model_message.parts)
        
        if has_tool_calls and ai_calls < MAX_AI_CALLS:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Run the graph
    app = graph.compile()
    initial_state = {"conversation": [types.Content(role="user", parts=[types.Part(text=text)])]}
    final_state = await app.ainvoke(initial_state)
    
    # Extract the results from the final state and metadata
    conversation = final_state["conversation"]
    
    # Build steps list in order
    steps = []
    ai_index = 0
    tool_index = 0
    for msg in conversation[1:]:  # skip the initial user message
        if msg.role == "model":
            steps.append(ai_step(ai_index + 1, metadata["ai_results"][ai_index]))
            ai_index += 1
        elif msg.role == "user":  # tool reply message
            # This message has function responses; count how many
            func_responses = [part.function_response for part in msg.parts if part.function_response]
            for _ in func_responses:
                tool_name, tool_result, seconds = metadata["tool_calls_and_results"][tool_index]
                steps.append(format_tool_step(tool_name, tool_result, seconds))
                tool_index += 1
    
    # Sum tokens
    total_input = sum(r["usage_metadata"]["input_tokens"] for r in metadata["ai_results"])
    total_output = sum(r["usage_metadata"]["output_tokens"] for r in metadata["ai_results"])
    total_tokens = sum(r["usage_metadata"]["total_tokens"] for r in metadata["ai_results"])
    
    # Extract reply text from the last model message
    last_model_message = next((msg for msg in reversed(conversation) if msg.role == "model"), None)
    reply_text = ""
    if last_model_message:
        reply_text = "".join(part.text for part in last_model_message.parts if part.text and not part.thought).strip()
    
    # Build tool_results for handler.py to use for citations
    tool_results = []
    for tool_name, result, _ in metadata["tool_calls_and_results"]:
        if not isinstance(result, Exception):
            tool_results.append({"name": tool_name, "data": result})
    
    return {
        "reply": reply_text,
        "steps": steps,
        "ai_calls": len(metadata["ai_results"]),
        "input_tokens": total_input,
        "output_tokens": total_output,
        "total_tokens": total_tokens,
        "tool_results": tool_results,
    }
