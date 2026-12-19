# Module 4 Audit Trail

## Start, 2026-12-19T15:22:01Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the module prompt, existing code, test file, and checklist. Created guide-docs structure and audit trail.
**Decision:** Starting Module 4: implementing `decide_claim()` function with three business rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates) in plain Python without AI, files, or database calls.


## Requirements, 2026-12-19T15:23:15Z
**Student said:** "next"
**Done:** Moving to Requirements stage. Writing verification questions.
**Decision:** Proceeding to gather requirements for the three business rules.


## Requirements (answers received), 2026-12-19T15:25:18Z
**Student said:** "proceed"
**Done:** Student accepted the recommendations. Writing requirements.md.
**Decision:** Using recommended answers: duplicates win over deadline, all rules run, lowercase normalization, at-limit passes, 30 days passes.


## Requirements (approved), 2026-12-19T15:26:27Z
**Student said:** "approved"
**Done:** Requirements approved. All checklist items passed.
**Decision:** Moving to Execution Plan stage.


## Execution Plan (approved), 2026-12-19T15:27:13Z
**Student said:** "approved"
**Done:** Execution plan approved. All checklist items passed.
**Decision:** Moving to Code Generation Plan stage.


## Code Generation Plan (approved), 2026-12-19T15:28:02Z
**Student said:** "approved"
**Done:** Code generation plan approved. All checklist items passed.
**Decision:** Moving to Code and Test Run stage. Starting implementation.


## Code and Test Run, 2026-12-19T15:31:06Z
**Student said:** (continuing from approved code generation plan)
**Done:** Implemented decide_claim() with helper function _normalize_vendor(), all three business rules (FIN-001, FIN-003, FIN-008), and decision logic. All tests pass, check.py passes, integration test passes.
**Decision:** Code complete. All 10 steps in code generation plan are ticked. Ready for student's done checks and approval.


## Finish, 2026-12-19T15:40:09Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Student approved. Writing Finish entry in audit.md, updating guide-state.md, staging files, running key check, and committing.
**Decision:** Module 4 complete. Ready to commit.
