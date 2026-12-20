# Module 5: Requirement Verification Questions

## 1. Token expiry boundary condition
When checking if a token is expired, should a token whose expiry timestamp exactly equals `now` be considered expired or still valid?

**Options:**
- A. Expired (at or after the expiry means expired) ✓ **Recommended**
- B. Still valid (only strictly after the expiry is expired)
- C. Other (please describe)

**Why A:** The module prompt says "at or after the expiry is expired," and the test `test_an_expired_link_is_refused` checks both `NOW - 1` (clearly expired) and `NOW` (boundary), expecting both to return "expired".

[Answer]: A. Expired (at or after the expiry means expired)

---

## 2. Invalid token format validation order
When `check_token()` finds a token is badly formed (wrong number of parts, bad claim ID pattern, etc.), should it return immediately or first verify the signature?

**Options:**
- A. Return "invalid" immediately without checking the signature ✓ **Recommended**
- B. Always check the signature first, then check the format
- C. Other (please describe)

**Why A:** Checking the signature on a malformed token wastes time and might fail in unexpected ways. The docstring says to check "wrong form" or "a signature that doesn't match," listing form first.

[Answer]: A. Return "invalid" immediately without checking the signature

---

## 3. Empty string handling in check_token
If `check_token()` receives an empty string or whitespace-only token, what should it return?

**Options:**
- A. ("invalid", "", "") ✓ **Recommended**
- B. Raise an exception
- C. Other (please describe)

**Why A:** The test `test_a_badly_formed_token_is_refused` includes `""` (empty string) and expects `("invalid", "", "")`. Exceptions aren't mentioned in the contract.

[Answer]: A. ("invalid", "", "")

---

## 4. record_decision return value when claim doesn't exist
If `record_decision()` is called with a claim_id that doesn't exist in the database, what should it return?

**Options:**
- A. False (the UPDATE matched zero rows, so this wasn't the first click) ✓ **Recommended**
- B. Raise an exception
- C. Other (please describe)

**Why A:** The function's contract says it returns True if "this click was first" (row count = 1) and the test `test_a_claim_that_is_not_waiting_is_never_changed` expects False when the status is not 'manager_review'. A non-existent claim also gives row count = 0.

[Answer]: A. False (the UPDATE matched zero rows, so this wasn't the first click)

---

## Assumptions

I am making these assumptions based on the code and tests I've read:

1. **Claim ID format:** A valid claim ID matches the pattern `EXP-\d+` (EXP- followed by digits), as shown in the tests and the TOKEN_PATTERN regex in `approvals.py`.

2. **Decision values:** The only valid decision values are "approve" and "reject" (lowercase), as defined in the DECISIONS dict in `approvals.py` and checked in the tests.

3. **Signature format:** The signature must be exactly 64 lowercase hexadecimal characters (0-9, a-f), as HMAC-SHA256 produces 32 bytes = 64 hex characters.

4. **Expiry format:** The expiry timestamp is 1 to 12 decimal digits (Unix timestamp in seconds), as shown in the TOKEN_PATTERN regex.

5. **UTF-8 encoding:** When computing the HMAC, the payload string is encoded as UTF-8 bytes, which is Python's default for `str.encode()`.

6. **Case sensitivity:** The signature must be lowercase hex. The tests check for lowercase explicitly with `all(c in "0123456789abcdef" for c in sign("a", KEY))`.

Do these assumptions match your understanding, or should any be adjusted?
