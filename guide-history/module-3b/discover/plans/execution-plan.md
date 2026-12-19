# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regular expression to find all staff IDs in the text (pattern: `E` followed by 3 digits, case-insensitive)
- If any found ID is different from `asker_id` (comparing case-insensitively), return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import `langgraph` classes: `StateGraph`, `END`
- Import `TypedDict` from `typing` for the state schema
- Define the state structure (a `TypedDict` with a `conversation` field holding the list of `Content` objects)
- Define the model step: call `list_tools()`, call `call_model()`, append the result to conversation, return the update
- Define the tool step: for each tool call, call `call_tool()`, collect results, build the tool reply message with `tool_reply()`, append to conversation, return the update
- Define the routing function: check if tool calls exist and `ai_calls < MAX_AI_CALLS`; return "tools" or END
- Build the graph: add both nodes, set "model" as entry point, add conditional edge from "model", add edge from "tools" back to "model"
- Compile and invoke the graph
- Extract the reply text, steps, tokens, and tool results from the final conversation and return them

## Tests to Run

1. `uv run pytest tests/test_module3b.py` - all 7 tests in the locked test file
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 from the handbook
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI or tool call
5. `uv run check.py` - the project's lint and format checks

## What We Will Not Do

- **Conversation memory:** Each message starts fresh; conversation history from earlier messages is not kept
- **Questions back to the user:** The agent does not ask clarifying questions; it answers from the tools or says it cannot
- **YAML allow-list:** No configuration file controls which staff IDs or tools are allowed
- **Retry logic:** If a tool fails, the error goes to the model once; no automatic retries
- **Streaming responses:** The agent runs to completion before returning the reply

