# Module 3a: Requirement Verification Questions

## Question 1: Empty employee ID in context
If `asker_id` is an empty string (`""`), should the tool treat it as missing and raise an error, or return an empty list?

**Options:**
- A. Raise an error (treat empty string same as None)
- B. Return empty list (treat it as a valid employee ID that has no claims)
- C. Other (please describe)

**Recommended:** A - An empty string is not a valid employee ID, so we should fail safely rather than returning data incorrectly.

[Answer]: A - An empty string is not a valid employee ID, so we should fail safely rather than returning data incorrectly.

---

## Question 2: CSV parsing and missing fields
If a row in `expense_claims.csv` is missing a field (for example, no `decided_by` for pending claims), should the tool include that field with an empty string, or omit it from the JSON?

**Options:**
- A. Include it with an empty string (e.g., `"decided_by": ""`)
- B. Include it with `null` (e.g., `"decided_by": null`)
- C. Omit the field entirely from that claim's JSON
- D. Other (please describe)

**Recommended:** A - Return every field for every claim, so the model always sees the same structure. Use empty string to match how Python's csv module reads missing values.

[Answer]: A - Return every field for every claim, so the model always sees the same structure. Use empty string to match how Python's csv module reads missing values.

---

## Question 3: Date field names
The CSV has two date fields: `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed). Should both be returned, or only one?

**Options:**
- A. Return both dates
- B. Return only `expense_date`
- C. Return only `submitted_on`
- D. Other (please describe)

**Recommended:** A - Both dates matter. The model might need to know when the expense happened (to check policy rules) and when it was submitted (for processing time).

[Answer]: A - Both dates matter. The model might need to know when the expense happened (to check policy rules) and when it was submitted (for processing time).

---

## Question 4: Amount data type
Should the `amount` field be returned as a number (e.g., `4200`) or a string (e.g., `"4200"`)?

**Options:**
- A. Number (JSON number type, so the model can do calculations)
- B. String (keeps exact format from CSV)
- C. Other (please describe)

**Recommended:** A - Amounts are numeric data, so use JSON numbers. The model might need to sum or compare amounts.

[Answer]: A - Amounts are numeric data, so use JSON numbers. The model might need to sum or compare amounts.

---

## Question 5: Sorting with duplicate submitted_on dates
If two claims have the same `submitted_on` date, what order should they appear in the result?

**Options:**
- A. Keep the CSV order (stable sort)
- B. Sort by `claim_id` as a tiebreaker (secondary sort)
- C. The order doesn't matter for ties
- D. Other (please describe)

**Recommended:** C - The tests only check that E012's claims come back as EXP-0031 then EXP-0027, which are on different dates (2026-12-02 and 2026-11-20). We don't need a tiebreaker.

[Answer]: C - The tests only check that E012's claims come back as EXP-0031 then EXP-0027, which are on different dates (2026-12-02 and 2026-11-20). We don't need a tiebreaker.

---

## Question 6: CSV file not found
If `data/expense_claims.csv` doesn't exist when the tool is called, should it raise an error or return an empty list?

**Options:**
- A. Raise an error (file is required configuration)
- B. Return empty list (treat as "no claims")
- C. Other (please describe)

**Recommended:** A - A missing CSV is a setup problem, not a "no data" case. Raise an error so the issue is visible.

[Answer]: A - A missing CSV is a setup problem, not a "no data" case. Raise an error so the issue is visible.

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **CSV structure is stable**: The CSV has the exact columns shown in the sample, in that order. We'll read all rows as-is.

2. **No CSV validation needed**: We won't check if amounts are valid numbers or dates are parseable in this tool. If the CSV is malformed, the tool can fail.

3. **Case-sensitive employee IDs**: `E012` and `e012` are different. We'll match exactly as given.

4. **All claims in one file**: There's only one `expense_claims.csv`. We won't check multiple files or directories.

5. **Tool runs synchronously**: Reading the CSV and filtering happens in the same call. We won't cache or index the data.

6. **No pagination**: Return all matching claims at once. The tests suggest employees have only a few claims each.

