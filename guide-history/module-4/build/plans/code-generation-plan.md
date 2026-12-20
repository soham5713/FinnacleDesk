# Code Generation Plan - Module 4

## Steps to Implement `decide_claim()` in `claim_rules.py`

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str`
  - Convert vendor to lowercase
  - Use `" ".join(vendor.split())` to collapse multiple spaces to one
  - Return the normalized string
  - This helper ensures consistent vendor comparison for duplicate detection

- [x] **Step 2:** Build the duplicate detection set at the start of `decide_claim()`
  - Create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`
  - Use a set comprehension: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
  - This makes duplicate checks O(1) lookup instead of O(n) search

- [x] **Step 3:** Parse the claim's expense date
  - Convert `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` using `date.fromisoformat()`
  - This allows date arithmetic for the age check

- [x] **Step 4:** Implement FIN-001 check (meal limit by grade)
  - Get the grade from `claim["grade"]`
  - Check if `grade in rules["meal_limit"]` to see if limit is known
  - If known, check if `claim["amount"] <= rules["meal_limit"][grade]`
  - Build check dict: `{"rule_id": "FIN-001", "name": "Meal expense within grade limit", "checked": "...", "passed": ...}`
  - The `checked` field shows what was compared (e.g., "₹2,500 against limit of ₹2,500 for grade 3")

- [x] **Step 5:** Implement FIN-003 check (deadline)
  - Calculate age in days: `(today - expense_date).days`
  - Check if `age <= rules["max_age_days"]`
  - Build check dict: `{"rule_id": "FIN-003", "name": "Expense within deadline", "checked": "...", "passed": ...}`
  - The `checked` field shows what was compared (e.g., "30 days old, limit is 30 days")

- [x] **Step 6:** Implement FIN-008 check (duplicate)
  - Normalize the claim's vendor: `_normalize_vendor(claim["vendor"])`
  - Check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set
  - Build check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate claim", "checked": "...", "passed": ...}`
  - The `checked` field shows what was compared (e.g., "No earlier claim for Cafe Aroma on 2026-12-07")

- [x] **Step 7:** Store all three checks in a list
  - Create `checks = [fin001_check, fin003_check, fin008_check]`
  - This ensures all three checks are always present in the result

- [x] **Step 8:** Apply decision logic based on check results
  - If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if FIN-001 failed (over limit or no limit known): `decision = "manager_review"`, `decided_by = ""`
  - Else (all three passed): `decision = "approved"`, `decided_by = "AUTO-001"`

- [x] **Step 9:** Return the result dictionary
  - `return {"decision": decision, "decided_by": decided_by, "checks": checks}`
  - This matches the contract in the docstring

- [x] **Step 10:** Run tests and verify
  - Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass
  - Run `uv run pytest` to verify no regression in earlier modules
  - Run `uv run check.py` to verify code quality
  - Test the integration with `uv run ask.py --receipt receipts/RC-14.png --as E012` and confirm

## Implementation Notes

- **Why lowercase for normalization?** Consistent with Python conventions for case-insensitive comparison. Either lowercase or uppercase works; lowercase is chosen for readability.

- **Why date arithmetic?** Using `(today - expense_date).days` gives us the exact number of days between two dates, handling month boundaries and leap years correctly. String comparison would fail for dates in different months.

- **Why all checks run?** Even when one rule fails, running all three gives the manager complete information about what passed and what didn't. This visibility is valuable for auditing and debugging.

- **Why check priority FIN-008 > FIN-003 > FIN-001?** A duplicate is an immediate refusal (someone already claimed this). A late claim is a policy violation (also refusal). Over-limit or unknown-grade needs human judgment (manager review, not refusal). This priority is confirmed by test `test_a_duplicate_wins_over_the_deadline`.
