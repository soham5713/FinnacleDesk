# Module 3a: Execution Plan

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (change)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This includes:

- An empty Pydantic model `GetMyExpenseClaimsInput` with no fields (following the pattern of `SearchHandbookInput`)
- The `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes a `ctx: Context` parameter to access request metadata
  - Reads the asker ID from `ctx.request_context.meta.asker_id` using `getattr()` 
  - Raises a `ValueError` if asker ID is missing or empty
  - Reads `data/expense_claims.csv` using Python's `csv.DictReader`
  - Filters claims to only those where `employee_id` matches the asker
  - Converts the `amount` field from string to integer
  - Sorts the filtered claims by `submitted_on` in descending order (newest first)
  - Returns the claims as a JSON string using `json.dumps()`
  - Logs the call to stderr using the existing `logger`

The tool's docstring describes what it returns, lists all eight fields with their formats (dates as YYYY-MM-DD, amounts in rupees as numbers), and states it takes no input.

**Why this file:** It's the MCP server where tools are defined. The existing `search_handbook` tool shows the exact pattern to follow.

## Tests to Write

No new tests are needed. The module provides `tests/test_module3a.py` with seven locked tests that verify all functional requirements and guardrails.

If I want to add extra tests (for example, testing CSV parsing edge cases), I would create a separate `tests/test_module3a_extra.py` file without modifying the locked tests.

## What Will Not Be Done

- **No changes to `mcp_runtime.py`**: It already passes `asker_id` in the request metadata correctly.
- **No changes to `handler.py`**: Part 3b (the next module) will add the agent that calls this tool. For now, the tool exists but isn't called by the chat page.
- **No changes to the locked test file**: `tests/test_module3a.py` is given and must pass as-is.
- **No CSV validation**: The tool won't check if dates are valid or amounts are positive. If the CSV is malformed, it's acceptable for the tool to fail.
- **No caching or indexing**: The tool reads the CSV on every call. With synthetic test data (6 claims total), performance is not a concern.
- **No employee validation**: Unknown employee IDs (like E999) return an empty list, not an error. The tests explicitly check this behavior.

## Order of Work

1. Write the empty Pydantic input model
2. Write the tool function with its docstring
3. Add the asker ID check (security guardrail)
4. Add CSV reading and filtering logic
5. Add amount conversion to integer
6. Add sorting by `submitted_on` descending
7. Run all four success criteria checks

