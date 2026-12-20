# Execution Plan - Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function with the three business rules.

**Changes:**
- Add a helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase and collapses multiple spaces to one space. This ensures consistent duplicate detection.
- Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once at the start for O(1) duplicate lookup.
- Implement FIN-001: Check if the grade exists in `rules["meal_limit"]`. If yes, check if `amount <= limit`. Record the check result.
- Implement FIN-003: Parse `expense_date` to a `datetime.date` object, calculate age in days as `(today - expense_date).days`, check if `age <= rules["max_age_days"]`. Record the check result.
- Implement FIN-008: Normalize the claim's vendor, check if `(normalized_vendor, expense_date)` is in the duplicate set. Record the check result.
- Apply decision logic: FIN-008 fails → refused; FIN-003 fails → refused; FIN-001 fails → manager_review; all pass → approved.
- Return the result dict with `decision`, `decided_by`, and `checks` list.

**Lines changed:** Approximately 60-80 lines (the function body plus helper).

## Tests to Write

No new tests. The locked test file `tests/test_module4.py` has 11 tests that cover all requirements. If I want to add extra tests (for example, testing the normalize helper directly), I'll create `tests/test_module4_extra.py`, but the module doesn't require it.

## Tests to Run

1. `uv run pytest tests/test_module4.py` - must pass all 11 tests
2. `uv run pytest` - must pass all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` - must show "Approved automatically (AUTO-001)"
4. `uv run check.py` - must pass all checks

## What We Will Not Do

- **No changes to other files:** `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py`, and the test file remain unchanged.
- **No new abstractions:** No separate class, no config file, no database schema. The function is self-contained.
- **No extra features:** No logging, no metrics, no caching of results. Pure function only.
- **No optimizations beyond the duplicate set:** The function processes one claim at a time, which is sufficient for the desk's use case.

## Work Estimate

One unit of work: implementing `decide_claim()` with the three rules and the helper function. The function is about 60-80 lines total.
