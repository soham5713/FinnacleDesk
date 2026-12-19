# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When detecting another employee's staff ID in the guard, should the pattern:

A. Match only the exact format `E` followed by 3 digits (E012, e012), case-insensitive ✓ **Recommended**
B. Also match formats like "employee 012" or "staff E012"
C. Use a loose match that finds any E followed by digits
D. Other (please describe)

**Why A:** The tests show `E012` and `e012` formats; matching only this pattern keeps the guard simple and predictable.

[Answer]: A. Match only the exact format `E` followed by 3 digits (E012, e012), case-insensitive

---

## Question 2: What if the message contains multiple staff IDs?
If the message mentions both the asker's ID and another employee's ID (for example, "Compare my claims with E012's"), should the guard:

A. Refuse the message (any mention of another ID blocks it) ✓ **Recommended**
B. Allow it (the asker's own ID is present)
C. Count the IDs and refuse only if there are more other IDs than the asker's
D. Other (please describe)

**Why A:** The guardrail says "a question about another employee's claims is refused"; even a comparison leaks information about another employee.

[Answer]: A. Refuse the message (any mention of another ID blocks it)

---

## Question 3: Agent state structure
The agent's LangGraph state should track:

A. Only the conversation (list of Content objects), and calculate totals at the end ✓ **Recommended**
B. The conversation plus running totals for tokens and counts, updated in each step
C. Separate lists for the conversation, steps, and tool results
D. Other (please describe)

**Why A:** LangGraph nodes return updates to merge into state; keeping conversation only in state and deriving the rest in the final return keeps the state minimal.

[Answer]: A. Only the conversation (list of Content objects), and calculate totals at the end

---

## Question 4: When a tool call fails
If `call_tool()` raises an exception (for example, the MCP server is down), should the agent:

A. Pass the error to the model as a tool result, let the model try again or answer ✓ **Recommended**
B. Stop immediately and return an empty reply
C. Retry the tool call once before giving up
D. Other (please describe)

**Why A:** `model_tools.tool_reply()` already handles both results and exceptions; the model can decide whether to try another approach or tell the user.

[Answer]: A. Pass the error to the model as a tool result, let the model try again or answer

---

## Question 5: Reply text when the limit is reached
If the agent stops after 4 AI calls without getting a text reply (the model kept asking for tools), should the returned reply be:

A. An empty string "" ✓ **Recommended**
B. A fixed message like "I couldn't complete that request"
C. The last thing the model said, even if it was only tool calls
D. Other (please describe)

**Why A:** The test expects `reply` to be `""` when stopped at the limit; `handler.py` already replaces empty replies with "I couldn't answer that here. Please contact the Finance team."

[Answer]: A. An empty string ""

---

## Question 6: LangGraph routing edge logic
After the model step, the edge should route to:

A. Tool step if `tool_calls` exist and `ai_calls < MAX_AI_CALLS`; otherwise END ✓ **Recommended**
B. Tool step if any tools were called, regardless of the call count
C. Always to tool step, which decides whether to call tools or end
D. Other (please describe)

**Why A:** The edge checks conditions and routes; the guardrail requires stopping after 4 AI calls, so the edge enforces that limit.

[Answer]: A. Tool step if `tool_calls` exist and `ai_calls < MAX_AI_CALLS`; otherwise END

---

## Assumptions

1. **Staff ID format:** Staff IDs are always one letter `E` followed by exactly 3 digits (E012, e012), case-insensitive.

2. **Guard runs first:** The guard runs before the agent in `handler.py`, so if the guard refuses, the agent never runs.

3. **LangGraph version:** Using `langgraph==1.2.16` as pinned in `pyproject.toml`.

4. **State updates:** Only nodes (steps) update state; edges only route. This is a LangGraph requirement.

5. **Tool results format:** Each tool result is stored as `{"name": tool_name, "data": tool_return_value}` for citation tracking in `handler.py`.

6. **No conversation history:** This module doesn't implement conversation memory; each message starts fresh with just the user's text.

