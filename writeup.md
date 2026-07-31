# Week 8 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## Instructions

Fill out all of the `TODO`s in this file.

## Submission Details

Name: **Jeffery Wang** \
This assignment took me about **6** hours to do. 


## Task 1: Add more endpoints and validations
a. Links to relevant commits/issues
> PR: https://github.com/jeggery469/week8ai/pull/1 (branch `task-1-endpoints-validation`, commit `a9c97af`)

b. PR Description
> **Problem:** The starter's `notes`/`action-items` routers were missing a few basic CRUD operations (no single-item GET for action items, no DELETE for either resource), had no input validation (blank titles/descriptions were accepted), and silently fell back to the default sort order when given an unrecognized `sort` query param instead of telling the caller their request was wrong.
>
> **Approach:** Added `GET/DELETE /action-items/{id}` and `DELETE /notes/{id}`. Added Pydantic field validators on `NoteCreate`/`NotePatch`/`ActionItemCreate`/`ActionItemPatch` to reject blank/whitespace-only strings (422). Replaced the silent `hasattr` sort fallback with a shared `resolve_sort()` helper in `db.py` that checks the field against an explicit allow-list and raises `400` for unknown fields; also constrained `skip >= 0` and `limit >= 1`.
>
> **Testing performed:**
> ```bash
> cd week8 && PYTHONPATH=. pytest -q backend/tests
> ```
> 9 passed. New tests: delete-then-404, blank-field rejection (422), invalid-sort-field rejection (400), missing-item GET/DELETE (404).
>
> **Tradeoffs / follow-ups:** Also fixed an unrelated pre-existing Windows-only bug where the sqlite test DB file couldn't be deleted during fixture teardown (`engine.dispose()` was missing before `os.unlink`) — flagging it here since it's an incidental fix, not part of this task's scope.

c. Graphite Diamond generated code review
> **Unavailable — Graphite account provisioning bug.** Despite completing GitHub authentication (Graphite GitHub App installed on the personal account with "All repositories" access, confirmed working) and enabling the repo in Graphite's Inbox (all 4 PRs visible there), the account's Billing page shows "Team plan — Expired" immediately upon first sign-in, which blocks AI Reviews from running. This was reproduced identically on a second, completely fresh GitHub account (different login, added as a collaborator on this repo), ruling out account-specific history as the cause. Support was contacted; no response in time for submission. See the writeup intro / conversation log for the full troubleshooting trail (GitHub App reinstall, repo-access reconfirmation, plan-selection attempts).

## Task 2: Extend extraction logic
a. Links to relevant commits/issues
> PR: https://github.com/jeggery469/week8ai/pull/2 (branch `task-2-extraction-logic`, commit `1e5e48a`)

b. PR Description
> **Problem:** `extract_action_items()` only recognized two prefixes (`todo:`, `action:`) and lines ending in `!`. It couldn't detect markdown checkboxes, urgency language, hashtags, or due dates, so it missed a lot of realistic note content.
>
> **Approach:** Extended the prefix list (`fixme:`, `follow-up:`, `next:`), added checkbox parsing (`- [ ]` / `- [x]`, skipping already-checked items), and urgency-keyword detection (`urgent`, `asap`, `important`, `critical`). Kept `extract_action_items()`'s signature/return type (`list[str]`) unchanged for backward compatibility, and added two new functions for richer analysis: `extract_hashtags()` and `extract_action_items_detailed()`, the latter returning per-item `completed`/`priority`/`tags`/`due` metadata.
>
> **Testing performed:**
> ```bash
> cd week8 && PYTHONPATH=. pytest -q backend/tests
> ```
> 7 passed, including the original `test_extract_action_items` (untouched) plus new tests for checkboxes, prefixes/urgency, hashtags, and the detailed extractor's metadata.
>
> **Tradeoffs / follow-ups:** `extract_action_items_detailed()` isn't wired into any endpoint yet — it's a service-layer capability only. A natural follow-up would be a `POST /notes/{id}/extract` endpoint that auto-creates `ActionItem` rows from a note's content.

c. Graphite Diamond generated code review
> **Unavailable — same Graphite account provisioning bug as Task 1** (see PR #1's writeup entry for the full explanation). Not repeated per-task; the blocker is account-level, not PR-specific.

## Task 3: Try adding a new model and relationships
a. Links to relevant commits/issues
> PR: https://github.com/jeggery469/week8ai/pull/3 (branch `task-3-new-model`, commit `7f8cdda`)

b. PR Description
> **Problem:** The task asked for a new model with relationships; the app had no concept of organizing notes beyond free-text search.
>
> **Approach:** Added a `Tag` model plus a `note_tags` many-to-many association table (with `ON DELETE CASCADE`), and a `Note.tags` relationship (`lazy="selectin"` to avoid N+1 queries on list endpoints). Added `POST/DELETE /notes/{id}/tags` to attach/detach a tag by name (case-insensitive, dedups, auto-creates the tag), `GET /notes/tags` to list all tags, and a `?tag=` filter on `GET /notes/`.
>
> **Testing performed:**
> ```bash
> cd week8 && PYTHONPATH=. pytest -q backend/tests
> ```
> 5 passed, including a new relationship test covering attach/dedup/detach, the tag-filter query, and the 404 path for tagging a nonexistent note.
>
> **Tradeoffs / follow-ups:** No endpoint to delete a `Tag` outright (only detach from a note) — orphaned tags with zero notes are left in place, which is fine for this scope but would need a cleanup job or cascade-on-last-detach if tag lifecycle becomes a real concern.

c. Graphite Diamond generated code review
> **Unavailable — same Graphite account provisioning bug as Task 1** (see PR #1's writeup entry for the full explanation).

## Task 4: Improve tests for pagination and sorting
a. Links to relevant commits/issues
> PR: https://github.com/jeggery469/week8ai/pull/4 (branch `task-4-pagination-tests`, commit `1e27591`)

b. PR Description
> **Problem:** Pagination and sorting existed on both list endpoints but had almost no test coverage — no check that ascending vs. descending actually flips the order, that `skip`/`limit` slice correctly, or that boundary conditions (over-max `limit`, `skip` past the end) behave sensibly.
>
> **Approach:** Added `backend/tests/test_pagination_sorting.py` with 11 new tests across notes and action items: default sort order, explicit ascending/descending sort, sorting by a non-timestamp field (`title`), skip+limit slicing, skip-past-end returning an empty list, `limit` over 200 rejected with 422, the `completed` filter combined with pagination, and the current (main-branch) fallback behavior for an unrecognized `sort` value. Added a small `time.sleep(0.01)` between fixture inserts so `created_at`-based ordering assertions aren't flaky when records are created faster than the clock's effective resolution.
>
> **Testing performed:**
> ```bash
> cd week8 && PYTHONPATH=. pytest -q backend/tests
> ```
> 14 passed; ran 3x in a row to confirm no flakiness.
>
> **Tradeoffs / follow-ups:** This branch intentionally tests `main`'s existing silent-fallback sort behavior rather than Task 1's stricter 400-on-invalid-sort validation, since each task branch was cut independently from `main` per the assignment instructions. If Task 1 and Task 4 are merged into the same `main`, the "unknown sort field falls back to default" test will need updating to expect 400 instead.

c. Graphite Diamond generated code review
> **Unavailable — same Graphite account provisioning bug as Task 1** (see PR #1's writeup entry for the full explanation).

## Brief Reflection

**Note on Graphite AI reviews:** despite completing GitHub authentication correctly (confirmed via GitHub's own installation settings) and getting all 4 PRs visible in Graphite's Inbox, the account was stuck in a "Team plan — Expired" billing state that blocked AI Reviews from ever running — reproduced on a second, independent GitHub account as well, which rules out it being specific to one account's history. Support was contacted but didn't respond in time. Parts (b) and (c) below can't be answered as asked since there are no Graphite comments to compare against; TODO: replace with support's resolution if/when it comes through, otherwise leave as documented above.

a. The types of comments you typically made in your manual reviews (e.g., correctness, performance, security, naming, test gaps, API shape, UX, docs).
> Across the 4 PRs, my comments clustered into a few categories: **API completeness** (missing single-item GET and DELETE endpoints that a REST resource would normally have), **input validation / correctness** (blank-string titles and descriptions were silently accepted; an unrecognized `sort` field silently fell back to a default instead of telling the caller their request was wrong), **test gaps** (pagination and sorting had almost no coverage of ordering direction, boundary conditions, or combined filters — the whole point of Task 4), and **data-modeling tradeoffs** (for the new `Tag` model, whether to cascade-delete on last detach or leave orphaned tags, which I flagged as a deliberate scope decision rather than an oversight). I also caught and fixed two incidental issues while working through the tasks that weren't part of any single task's scope: a Windows-only test-teardown bug (unreleased sqlite file handle) and accidentally-committed `__pycache__`/local db artifacts that should have been gitignored from the start.

b. A comparison of **your** comments vs. **Graphite's** AI-generated comments for each PR.
> N/A this submission — see note above. No Graphite comments were generated.

c. When the AI reviews were better/worse than yours (cite specific examples)
> N/A this submission — see note above.

d. Your comfort level trusting AI reviews going forward and any heuristics for when to rely on them.
> I'd treat an AI review as a fast, cheap first pass rather than a substitute for a human one — good for catching mechanical, checklist-style issues (missing validation, missing test cases for boundary conditions, inconsistent error handling across similar endpoints) that are easy to miss by eye but easy for a tool to enumerate systematically. I'd trust it less for judgment calls that depend on project context — e.g. whether an orphaned `Tag` with zero notes is a real problem worth solving now or acceptable scope-cutting, which needs product/team context an AI reviewer analyzing just the diff wouldn't have. My heuristic going forward: run the AI review first, use its comments as a checklist to triage quickly, but still read the diff myself for anything touching data modeling, security, or cross-cutting behavior. Separately, this assignment surfaced a heuristic I hadn't fully appreciated before: the tooling itself has to actually work — I lost most of the 6 hours not to reviewing code but to a Graphite account-provisioning bug (reproduced identically on two independent GitHub accounts) that blocked AI review from running at all, which is its own kind of lesson about depending on a third-party service for something as core as a review step in your workflow.



