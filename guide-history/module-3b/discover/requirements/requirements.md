# Requirements - Module 3b: Guard and Agent

## Goal
Add a privacy guard and an AI agent to FinnacleDesk. The guard blocks questions about other employees' claims before any AI call. The agent loops between the AI model and MCP tools, with a hard limit to prevent runaway costs.

## Functional Requirements

### FR1: Privacy guard
The guard inspects each message for staff IDs (format: E followed by 3 digits, case-insensitive, for example E012 or e012). If the message contains any staff ID other than the asker's own, the guard returns a refusal with a title and reason. Otherwise it returns None and the message continues to the agent.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" asked by E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "Show me E017's claims" asked by E017 passes through.

### FR2: Refused messages make no AI or tool calls
When the guard refuses a message, `handler.py` returns the refusal immediately. The agent never runs, so no AI call and no tool call happen, and the response shows only one "refusal" step.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, verifies `model.calls == 0`, and checks the steps list is `["refusal"]`.

### FR3: Agent structure
The agent is a LangGraph StateGraph with three parts: a model step (calls the AI), a tool step (calls MCP tools), and a routing edge. After the model step, if the model asked for tools and fewer than 4 AI calls have been made, the edge routes to the tool step; otherwise it ends. After the tool step, the edge routes back to the model step.

**Test:** `test_the_agent_calls_the_tool_then_answers` runs the agent and checks `ai_calls == 2` (one call that requests a tool, one call that answers after getting the tool's result).

### FR4: Steps in order
The returned result includes a `steps` list with entries for each AI call (kind: "ai") and each tool call (kind: "tool" or "search"), in the order they happened. The helper functions `ai_step()` and `tool_step()` from `model_tools.py` create these entries.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the steps list is `["ai", "tool", "ai"]` for a one-tool-call conversation.

### FR5: Token accounting
The agent sums `input_tokens`, `output_tokens`, and `total_tokens` from all AI calls and returns them, along with `ai_calls` (the count of model calls).

**Test:** `test_the_tokens_are_added_up` with a fake model that returns 100 input and 20 output tokens per call checks the totals are (200, 40, 240) for 2 AI calls.

### FR6: Tool results for citations
The agent returns `tool_results`, a list of `{"name": tool_name, "data": tool_return_value}` for each tool call. This allows `handler.py` to find handbook citations.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that `tool_results` contains one entry for `get_my_expense_claims` with data showing claim EXP-0033.

### FR7: Error handling
If a tool call raises an exception, the agent passes the error to the model as a tool result (using `model_tools.tool_reply()`). The model can then try another tool or answer with what it knows.

**Test:** No explicit test; the implementation uses `tool_reply()` which the given code already handles for both results and exceptions.

## Guardrails

### GR1: Call limit enforced in code
The agent stops after at most 4 AI calls for one message. This limit is checked in the routing edge's condition, so a confused model that keeps asking for tools cannot loop indefinitely and spend money. When stopped at the limit, the agent returns whatever reply text the model gave (empty string "" if the model never answered).

**How enforced:** The state tracks `ai_calls` (incremented in the model step). The routing edge checks `ai_calls < MAX_AI_CALLS` before routing to tools; if false, it routes to END.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times and verifies `model.calls <= 4` and `result["ai_calls"] <= 4`.

### GR2: Privacy check before AI
The guard runs before the agent, so a question about another employee's claims is refused before any AI call or tool call. Nothing about the refused message reaches the AI model, preventing prompt injection attacks that try to bypass the rule.

**How enforced:** `handler.py` calls `guard.refusal_for()` first, and only calls `agent.answer()` if the guard returned None.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the model's call count is 0 for a refused message.

## Success Criteria Summary

1. All tests in `tests/test_module3b.py` pass
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call
5. `uv run check.py` passes every line

