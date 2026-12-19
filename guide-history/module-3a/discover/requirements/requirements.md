# Module 3a: Requirements - Employee Expense Claims Tool

## Goal
Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted newest first. This is the first tool that accesses private employee data, so it enforces a critical security rule: an employee can only see their own claims, never anyone else's.

## Functional Requirements

### FR1: Tool returns claims for the calling employee only
The tool reads `asker_id` from the request's metadata (`ctx.request_context.meta.asker_id`) and returns only the expense claims where `employee_id` matches that asker. The AI model never provides the employee ID in the tool's arguments, so it has no way to request another employee's data.

**Test:** E017 calls the tool and receives only claim EXP-0033. E012 receives only EXP-0031 and EXP-0027.

### FR2: Claims are sorted newest first by submission date
The result is a JSON array of claims, sorted by `submitted_on` in descending order (most recent first).

**Test:** E012's claims come back as EXP-0031 (submitted 2026-12-02) then EXP-0027 (submitted 2026-11-20).

### FR3: Each claim includes all eight fields
Each claim in the JSON array has these fields, in any order: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, `category`, `amount` (as a JSON number, in rupees), `status`, `decided_by`, and `submitted_on` (YYYY-MM-DD). Fields with no value (like `decided_by` for pending claims) are included as empty strings.

**Test:** E017's claim EXP-0033 includes `expense_date` as "2026-12-07", `amount` as the number 4200, and all eight fields are present.

### FR4: Tool takes no inputs
The tool's input schema declares no properties, so the Pydantic model for inputs is empty. This prevents the AI model from providing an employee ID or any other parameter that could bypass the security rule.

**Test:** The tool's `inputSchema` has no `properties` field or an empty `properties` object.

### FR5: Unknown employees get empty result
If the `asker_id` is a valid employee ID but that employee has no claims in the CSV, the tool returns an empty JSON array `[]`, not an error.

**Test:** E999 (not in the CSV) calls the tool and receives `[]`.

## Guardrails

### GR1: No asker ID means the call is rejected
If `asker_id` is `None` or an empty string, the tool raises an error with a message that includes the word "asker". This prevents accidental calls without proper authentication context.

**How enforced:** The tool checks `getattr(ctx.request_context.meta, "asker_id", None)` at the start. If the result is falsy (`None` or `""`), it raises a `ValueError` before reading any data.

**Test:** A call with no `meta.asker_id` returns `isError=True` and a message containing "asker".

### GR2: CSV file must exist
If `data/expense_claims.csv` is missing, the tool raises an error immediately. A missing data file is a configuration problem, not a "no claims" case.

**How enforced:** The tool opens the file without a `try` block that catches `FileNotFoundError`, or it checks `Path.exists()` first and raises an error if false.

**Test:** (Implicit - setup requires the CSV. This guardrail prevents silent failures in production.)

### GR3: No output to stdout
The tool logs only to stderr (using `logger.info()` or `logger.error()`), never with `print()`. The MCP server uses stdout for the protocol, so any extra output breaks the connection.

**How enforced:** Use the existing `logger` instance already configured in `server.py`.

**Test:** (Verified by all tests passing - stdout corruption would break the MCP protocol.)

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module3a.py`**: Seven locked tests that check FR1-FR5 and GR1 by calling the tool through the real MCP server.

2. **Manual check with `tools_check.py`**: Run as E017 and E012 to see the claims list. Verifies FR1, FR2, and FR3 by inspection.

3. **Linting with `check.py`**: Ensures the desk still works end-to-end after adding the tool. Catches integration issues.

