# Requirements - Module 4: Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review. The function applies three business rules in pure Python with no AI calls, file access, or database queries. Everything it needs arrives as arguments, making it easy to test and impossible to fool with manipulated receipt text.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Limits are: Grade 1 = ₹1,500, Grade 2 = ₹2,000, Grade 3 = ₹2,500. A claim for exactly the limit passes. If the grade has no known limit (empty string or not in the rule card), the claim goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes` confirms ₹2,500 for Grade 3 passes. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` confirms ₹2,501 goes to manager review. `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms empty grade goes to manager review.

### FR2: Check expense age deadline (FIN-003)
The expense date must be at most 30 days old. If today is 2026-12-09 and the expense is 2026-11-09 (30 days), it passes. If the expense is 2026-11-08 (31 days), it is refused with `decided_by="FIN-003"`. Dates are compared as `datetime.date` objects, never as text.

**Test:** `test_thirty_days_old_passes` confirms 30 days passes. `test_thirty_one_days_old_is_refused_by_fin_003` confirms 31 days is refused with FIN-003.

### FR3: Check for duplicates (FIN-008)
A claim is a duplicate if an earlier claim has the same vendor and expense date. Vendor names are compared case-insensitively with extra spaces collapsed: "Cafe  Aroma" matches "CAFE AROMA". Build a set of (normalized_vendor, date) pairs once from `earlier_claims`, so each duplicate check is a single O(1) lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008` confirms a duplicate is refused with FIN-008. `test_same_vendor_on_another_day_is_not_a_duplicate` confirms same vendor on a different date is fine.

### FR4: All three checks always run
Even when one rule fails, all three checks run and are recorded in the `checks` list. Each check records `rule_id`, `name`, `checked` (what was compared), and `passed` (True/False). This gives visibility into what was evaluated.

**Test:** `test_each_check_says_what_was_compared` confirms every check has `checked` text and a boolean `passed`.

### FR5: Decision logic
- If FIN-008 fails (duplicate): return `{"decision": "refused", "decided_by": "FIN-008"}`.
- Else if FIN-003 fails (deadline): return `{"decision": "refused", "decided_by": "FIN-003"}`.
- Else if FIN-001 fails (over limit or no limit): return `{"decision": "manager_review", "decided_by": ""}`.
- Else (all pass): return `{"decision": "approved", "decided_by": "AUTO-001"}`.

**Test:** `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 takes priority over FIN-003 when both fail.

## Guardrails

**G1: Pure function, no side effects.** `decide_claim()` has no AI calls, no file reads, no database queries, no clock access. Everything it needs is passed as arguments. This makes the logic testable and immune to manipulation through receipt text or external data.

**Enforcement:** The function signature accepts only four arguments. The code uses only standard Python (datetime for date arithmetic, string methods for normalization, set for duplicate lookup). No imports of `gemini_client`, `claims_store`, or `app_now`.

**G2: Anything unclear goes to manager review, never to approval.** A claim is approved only when all three rules clearly pass. If the grade has no known limit, or any rule fails in an unexpected way, the decision is "manager_review", never "approved".

**Enforcement:** The logic checks `grade in rules["meal_limit"]` before approving. The else branch of every rule check leads to manager review or refusal, never approval.

**G3: Duplicates cannot slip through.** Vendor normalization is consistent: lowercase, spaces collapsed to one. The duplicate set is built once and used for every check.

**Enforcement:** Vendor normalization is a single helper (or inline expression) used in both set construction and lookup, so the same normalization applies to both sides of the comparison.

## How Each Requirement Will Be Tested

- **Unit tests:** `uv run pytest tests/test_module4.py` runs 11 locked tests covering all three rules, edge cases (at the limit, 30 vs 31 days, duplicate detection), and decision priority.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` files it and returns "Approved automatically (AUTO-001)".
- **Full test suite:** `uv run pytest` runs all tests, including earlier modules, to ensure no regression.
- **Code quality:** `uv run check.py` runs linting and type checks.
