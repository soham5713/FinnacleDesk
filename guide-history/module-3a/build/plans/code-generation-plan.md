# Module 3a: Code Generation Plan

## Steps

- [x] **Step 1:** Add the import for `csv` at the top of `finnacle_mcp_server/server.py` (after the existing imports, before the `load_dotenv()` call)

- [x] **Step 2:** Create the empty Pydantic input model `GetMyExpenseClaimsInput` as an empty class (no fields), following the pattern of `SearchHandbookInput`

- [x] **Step 3:** Write the tool function signature `get_my_expense_claims(ctx: Context) -> str:` with the `@mcp.tool()` decorator

- [x] **Step 4:** Write the tool's docstring describing what it returns (JSON array of expense claims), listing all eight fields with their formats (dates as YYYY-MM-DD, amounts in rupees as numbers), and stating it takes no input

- [x] **Step 5:** Read the asker ID using `getattr(ctx.request_context.meta, "asker_id", None)` and raise a `ValueError` with message "Missing asker ID" if it's falsy (None or empty string)

- [x] **Step 6:** Log the call to stderr using `logger.info()` with the asker ID

- [x] **Step 7:** Open and read `data/expense_claims.csv` using `csv.DictReader`, keeping it in a `with` block

- [x] **Step 8:** Filter the claims to only those where `claim["employee_id"]` equals the asker ID, building a list

- [x] **Step 9:** Convert the `amount` field from string to integer for each filtered claim (use `int()`)

- [x] **Step 10:** Sort the filtered claims by `submitted_on` in descending order using `sorted()` with `key=lambda c: c["submitted_on"]` and `reverse=True`

- [x] **Step 11:** Return the sorted claims as a JSON string using `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass

- [x] **Step 13:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033

- [x] **Step 14:** Run `uv run tools_check.py --as E012` and verify it lists only E012's claims (EXP-0031, EXP-0027) in that order

- [x] **Step 15:** Run `uv run check.py` and verify every line passes

