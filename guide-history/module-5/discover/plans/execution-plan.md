# Module 5: Execution Plan

## Files to Change

### `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload, key)`**: Compute HMAC-SHA256 of the payload (UTF-8 encoded) with the key, return as 64 lowercase hex characters. Use `hmac.new()` with `hashlib.sha256` and `.hexdigest()`.

2. **`make_token(claim_id, decision, expires_at, key)`**: Build the token by joining the three parts with dots, then append a dot and the signature from `sign()`.

3. **`check_token(token, key, now)`**: Split the token on dots, validate each part's format using regex and string checks, recompute the signature and compare with `hmac.compare_digest()`, check expiry. Return the appropriate tuple based on the outcome.

4. **`record_decision(conn, claim_id, new_status)`**: Execute one UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`. Get the row count from `cursor.rowcount` and return True if it's 1, False otherwise. Don't commit.

## Tests

### Module 5 tests
Run `uv run pytest tests/test_module5.py` after implementing all four functions. The tests cover:
- Signature generation and format
- Token creation and validation
- Changed characters and wrong keys
- Expired tokens
- First click records, second click changes nothing

### All tests
Run `uv run pytest` to ensure earlier modules still work.

### Manual testing
1. Check for waiting claims: `uv run approvals.py list`
2. If none exist, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
3. Test the Approve link: `uv run approvals.py decide "<link>"`
4. Test idempotency: run the same command again

### Code quality
Run `uv run check.py` to verify all quality checks pass.

## What I Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Create the secret key (handled by `approvals.py`)
- Modify database schema or add new tables
- Build web UI components (already done)
- Add logging or printing of the secret key

## Work Units

This is one unit of work: implement all four functions in `links.py` together, since `make_token()` calls `sign()`, `check_token()` uses `sign()` internally, and `record_decision()` is independent but completes the module's deliverable.
