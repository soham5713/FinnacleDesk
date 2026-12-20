# Module 5: Code Generation Plan

## Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Replace the `raise NotImplementedError` in `sign()` with:
  - Encode the payload string to UTF-8 bytes using `payload.encode('utf-8')`
  - Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
  - Return the hexadecimal digest using `.hexdigest()` (automatically lowercase)

## Step 2: Implement `make_token()` function
- [x] Replace the `raise NotImplementedError` in `make_token()` with:
  - Join the three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign(payload, key)` to get the signature
  - Return `f"{payload}.{signature}"`

## Step 3: Implement `check_token()` function
- [x] Import `re` at the top of `links.py` for pattern matching
- [x] Replace the `raise NotImplementedError` in `check_token()` with:
  - Split the token on dots: `parts = token.split('.')` and check length is 4
  - Extract the four parts: `claim_id, decision, expires_str, provided_sig = parts`
  - Validate claim_id matches `EXP-\d+` using regex
  - Validate decision is exactly "approve" or "reject"
  - Validate expires_str is 1-12 digits
  - Validate provided_sig is exactly 64 hex characters (0-9, a-f)
  - If any validation fails, return `("invalid", "", "")`
  - Recompute signature: `payload = f"{claim_id}.{decision}.{expires_str}"` then `computed_sig = sign(payload, key)`
  - Compare signatures using `hmac.compare_digest(computed_sig, provided_sig)` (never `==`)
  - If signatures don't match, return `("invalid", "", "")`
  - Parse expiry: `expires_at = int(expires_str)`
  - Check if expired: if `now >= expires_at`, return `("expired", claim_id, decision)`
  - Otherwise return `("ok", claim_id, decision)`
  - Wrap the entire logic in a try-except to catch any parsing errors and return `("invalid", "", "")`

## Step 4: Implement `record_decision()` function
- [x] Replace the `raise NotImplementedError` in `record_decision()` with:
  - Execute one UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
  - Get the row count: `changed = cursor.rowcount`
  - Return `changed == 1` (True if one row was updated, False otherwise)

## Step 5: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests (including earlier modules) pass

## Step 6: Manual testing
- [x] Run `uv run approvals.py list` to check for waiting claims
- [x] If no claims are waiting, file RC-10 as E013
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"

## Step 7: Code quality check
- [x] Run `uv run check.py` and verify all checks pass
