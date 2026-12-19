# Requirement Verification Questions - Module 4

## Question 1: When multiple rules fail, which one decides?
The docstring says a duplicate is refused with FIN-008, and a late claim with FIN-003. When a claim is both late and a duplicate, which rule's ID goes in `decided_by`?

A. FIN-008 (duplicate) takes priority over FIN-003 (deadline)  
B. FIN-003 (deadline) takes priority over FIN-008 (duplicate)  
C. Both rule IDs are listed (e.g., "FIN-003, FIN-008")  
D. Other (please describe)

**Recommended:** A. The docstring says "refused if a duplicate, else if past the deadline", which puts FIN-008 first. The test `test_a_duplicate_wins_over_the_deadline` confirms this.

[Answer]: A. FIN-008 (duplicate) takes priority over FIN-003 (deadline)

---

## Question 2: When FIN-001 fails (over limit or no limit known), which other rules still run?
If a claim is over the meal limit for the employee's grade, do we still check FIN-003 and FIN-008, or stop immediately?

A. Stop immediately; return manager_review without checking the other rules  
B. Check all three rules and record all results, then return manager_review  
C. Other (please describe)

**Recommended:** B. The test `test_each_check_says_what_was_compared` expects all checks to be present even when one fails. Running all three gives the manager complete information.

[Answer]: B. Check all three rules and record all results, then return manager_review

---

## Question 3: Normalizing vendor names for duplicate detection
"Cafe  Aroma" (two spaces) should match "CAFE AROMA". How should we normalize?

A. Convert to uppercase and collapse multiple spaces to one: "CAFE AROMA"  
B. Convert to lowercase and collapse multiple spaces to one: "cafe aroma"  
C. Strip all spaces entirely: "CAFEAROMA"  
D. Other (please describe)

**Recommended:** A or B (they both work). The test shows case-insensitive matching with space collapsing. I'll use lowercase for consistency with how Python typically handles case-insensitive comparisons.

[Answer]: A. Convert to uppercase and collapse multiple spaces to one: "CAFE AROMA"

---

## Question 4: What counts as "at the limit"?
The rule card says Grade 3 meal limit is ₹2,500. Is a claim for exactly ₹2,500 approved or sent to manager review?

A. Approved (at or under the limit passes)  
B. Manager review (only strictly under the limit passes)  
C. Other (please describe)

**Recommended:** A. The docstring says "at or under the limit" and the test `test_exactly_at_the_meal_limit_passes` confirms ₹2,500 for Grade 3 is approved.

[Answer]: A. Approved (at or under the limit passes)

---

## Question 5: Date arithmetic for the 30-day deadline
If today is 2026-12-09 and the expense is 2026-11-09, that's 30 days. Does it pass or fail?

A. Pass (30 days is "at most 30 days old")  
B. Fail (only 29 days or fewer pass)  
C. Other (please describe)

**Recommended:** A. The docstring says "at most max_age_days old" and the test `test_thirty_days_old_passes` confirms 30 days passes, while `test_thirty_one_days_old_is_refused` shows 31 fails.

[Answer]: A. Pass (30 days is "at most 30 days old")

---

## Assumptions

Based on the tests and docstring, I'm assuming:

1. **All three checks always run** and are recorded in the `checks` list, even when one fails. This gives visibility into what was evaluated.

2. **The order matters for refusal**: Check FIN-001, then FIN-003, then FIN-008. If FIN-008 fails (duplicate), that's the `decided_by`. If only FIN-003 fails (deadline), that's the `decided_by`. If only FIN-001 fails, return manager_review with empty `decided_by`.

3. **Date comparison uses Python's `datetime.date` objects** for the deadline calculation, not string comparison. The difference `(today - expense_date).days` tells us how old the claim is.

4. **The duplicate set is built once** at the start of the function from `earlier_claims`, not checked claim-by-claim in a loop. This makes each duplicate check O(1) instead of O(n).

5. **Unknown or empty grade** (like `grade=""`) means no limit is known, so the claim goes to manager_review, not approval.
