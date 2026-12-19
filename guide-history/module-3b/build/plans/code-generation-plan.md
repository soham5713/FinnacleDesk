# Code Generation Plan - Module 3b

## guard.py

- [x] Import `re` for regular expression matching
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` with `re.IGNORECASE`
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Check if any found ID differs from `asker_id` (case-insensitive comparison)
- [x] If another employee's ID is found, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] Otherwise return `None`

## agent.py

### Imports and state definition
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `Content` from `google.genai.types`
- [x] Import `ClientSession` from `mcp`
- [x] Import functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` as a `TypedDict` with one field: `conversation: list[Content]`

### Model step
- [x] Define `async def model_step(state)` that takes the state dict
- [x] Get the conversation from state
- [x] Count AI calls by filtering conversation for role="model"
- [x] Get tools from `await list_tools(session)` (session from closure)
- [x] Call `await call_model(conversation, tools)`
- [x] Append the returned `content` to conversation
- [x] Return `{"conversation": conversation}` to update state

### Tool step
- [x] Define `async def tool_step(state)` that takes the state dict
- [x] Get the conversation from state
- [x] Find the last model message in conversation
- [x] Extract tool calls from that message's parts
- [x] For each tool call, call `await call_tool(session, call.name, call.args, asker_id)` in a try/except
- [x] Collect pairs of (tool_call, result_or_exception)
- [x] Build the tool reply message with `tool_reply(pairs)`
- [x] Append the tool reply to conversation
- [x] Return `{"conversation": conversation}` to update state

### Routing function
- [x] Define `def should_continue(state)` that takes the state dict
- [x] Get the conversation from state
- [x] Count AI calls
- [x] Get the last model message
- [x] Check if it has tool calls and `ai_calls < MAX_AI_CALLS`
- [x] Return `"tools"` if yes, else `END`

### Graph construction
- [x] Create `StateGraph(AgentState)`
- [x] Add node `"model"` with `model_step`
- [x] Add node `"tools"` with `tool_step`
- [x] Set entry point to `"model"`
- [x] Add conditional edge from `"model"` using `should_continue`
- [x] Add edge from `"tools"` to `"model"`
- [x] Compile the graph

### Execution and result extraction
- [x] Build initial state with the user's message: `{"conversation": [Content(role="user", parts=[Part(text=text)])]}`
- [x] Invoke the graph with the initial state
- [x] Extract the final conversation from the result
- [x] Build the steps list by iterating through conversation: `ai_step()` for each model message, `tool_step()` for each user message with function responses
- [x] Sum tokens from all model messages' usage metadata
- [x] Extract reply text from the last model message
- [x] Extract tool results by iterating through user messages with function responses
- [x] Return dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results`

