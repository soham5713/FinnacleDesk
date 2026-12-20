# Module 5: Requirements

## Goal
Fill in four functions in `links.py` so the manager can approve or reject claims through signed links that cannot be forged, and where only the first decision is recorded even if the manager clicks twice.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` computes the HMAC-SHA256 of the payload string (encoded as UTF-8) using the given key, and returns it as 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` checks that `sign("EXP-0035.approve.1800172800", KEY)` returns a specific 64-character hex string, that different payloads and keys produce different signatures, and that all characters are in `"0123456789abcdef"`.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**Test:** `test_a_good_link_works` checks that the token starts with `"EXP-0035.approve."`, has exactly 3 dots (4 parts), and that `check_token()` accepts it.

### FR3: Validate tokens
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid" or "expired". It checks:
- Form: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expires_at is digits, signature is 64 hex chars
- Signature: recompute the HMAC of the first three parts and compare with `hmac.compare_digest` (never `==`)
- Expiry: if `now >= expires_at`, outcome is "expired"
- For "invalid", return `("invalid", "", "")`

**Test:** `test_a_changed_letter_is_refused` changes one character in various parts of a valid token and expects "invalid". `test_a_link_signed_with_another_key_is_refused` expects "invalid" for wrong key. `test_a_badly_formed_token_is_refused` checks empty string and malformed tokens. `test_an_expired_link_is_refused` checks that a token with expiry `NOW - 1` and expiry exactly `NOW` both return "expired".

### FR4: Record decisions atomically
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `"manager"`, but only if the claim's current status is `"manager_review"`. It returns True if the update changed a row (this click was first), or False if it changed nothing (someone already decided).

The function uses one UPDATE statement with a WHERE clause that includes both `claim_id = ?` AND `status = 'manager_review'`. The row count from `cursor.rowcount` tells us if this click was first. The function does not commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision` checks that the first call returns True and updates the database. `test_a_second_click_changes_nothing` checks that after one decision is recorded, a second call returns False and leaves the status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` checks that if the status is not "manager_review", the function returns False.

## Guardrails

### G1: Timing-safe signature comparison
Signatures must be compared with `hmac.compare_digest()`, never with `==`. This prevents timing attacks where an attacker measures how long the comparison takes to guess correct characters in a forged signature.

**Enforcement:** Use `hmac.compare_digest(computed_sig, provided_sig)` in `check_token()`. If you use `==`, the test may pass but the code violates the security requirement.

**Test:** Code review will check for `hmac.compare_digest`. The test `test_a_changed_letter_is_refused` indirectly verifies the signature is checked, but doesn't verify timing safety.

### G2: Race-condition-free decision recording
Two simultaneous clicks must not both record a decision. The database must decide which click was first, not the application code.

**Enforcement:** Use one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The database's row-level locking ensures only one UPDATE succeeds. Never read the status first and then write, because two clicks could both pass the read before either writes.

**Test:** `test_a_second_click_changes_nothing` runs sequentially, so it doesn't directly test race conditions. But the code structure (one guarded UPDATE) makes races impossible.

### G3: Never leak the secret key
The key must never be printed, logged, or committed to git. `data/approval.key` is already in `.gitignore`.

**Enforcement:** The four functions accept the key as a parameter but never print or log it. The finish checklist includes a staged-files key check.

**Test:** At finish, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (finds nothing), and check `git check-ignore data/approval.key` prints the file name.

## Out of Scope
- Changing any file other than `links.py`
- Creating the secret key (done by `approvals.py`)
- Building web pages or API routes (already done in `approval_pages.py`)
- Testing through the web UI (the module uses terminal commands)
