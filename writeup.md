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
> **Problem:** The app was missing some basic stuff. You couldn't get one single action item by itself, and you couldn't delete a note or an action item. Also, you could save a note with a blank title, which shouldn't be allowed. And if you typed a sort option that wasn't real, the app just quietly ignored it instead of telling you it was wrong.
>
> **What I did:** I added the missing "get one" and "delete" endpoints. I made blank titles and descriptions get rejected with an error instead of being saved. I also made bad sort options give a real error message instead of silently doing the wrong thing.
>
> **Testing:**
> ```bash
> cd week8 && PYTHONPATH=. pytest -q backend/tests
> ```
> All 9 tests passed. I added new tests for deleting things, rejecting blank fields, and rejecting bad sort options.
>
> **Extra notes:** I also fixed a small unrelated bug where tests couldn't clean up a database file on Windows.

c. Graphite Diamond generated code review
> **Couldn't get this to work — Graphite account problem.** I did everything right on my end: I connected my GitHub account to Graphite and gave it access to all my repos, and all 4 of my pull requests showed up in Graphite. But when I tried to turn on AI reviews, Graphite kept saying my plan was "expired" even though I just signed up. I even tried making a whole second GitHub account to test it, and the exact same thing happened there too. So this isn't something wrong with my account specifically — it seems like a bug on Graphite's side. I emailed their support but didn't hear back in time.

## Task 2: Extend extraction logic
a. Links to relevant commits/issues
> PR: https://github.com/jeggery469/week8ai/pull/2 (branch `task-2-extraction-logic`, commit `1e5e48a`)

b. PR Description
> **Problem:** The code that finds action items in your notes could only find two kinds of lines: ones starting with "todo:" or "action:", or ones ending with "!". It missed a lot of other stuff, like checklists or urgent-sounding notes.
>
> **What I did:** I taught it to also recognize more prefixes like "fixme:" and "next:", checklist boxes like "- [ ]", and words like "urgent" or "asap". I made sure the old function still works exactly the same way as before, and I added two new helper functions that give even more detail (like whether something is done, how urgent it is, and any hashtags).
>
> **Testing:**
> ```bash
> cd week8 && PYTHONPATH=. pytest -q backend/tests
> ```
> All 7 tests passed, including the original test plus new ones I added.
>
> **Extra notes:** The fancier new function isn't hooked up to any button/endpoint yet — that could be a fun thing to add later.

c. Graphite Diamond generated code review
> **Same problem as Task 1** — Graphite's billing bug blocked AI reviews for my whole account, not just this one PR. See Task 1 for the full story.

## Task 3: Try adding a new model and relationships
a. Links to relevant commits/issues
> PR: https://github.com/jeggery469/week8ai/pull/3 (branch `task-3-new-model`, commit `7f8cdda`)

b. PR Description
> **Problem:** The app didn't have any way to organize notes besides searching for text.
>
> **What I did:** I added a new `Tag` model, so a note can now have multiple tags and a tag can be on multiple notes. I added ways to add a tag to a note, remove a tag from a note, see all tags, and filter notes by tag.
>
> **Testing:**
> ```bash
> cd week8 && PYTHONPATH=. pytest -q backend/tests
> ```
> All 5 tests passed, including a test that adds and removes tags and checks the tag filter works.
>
> **Extra notes:** There's no way to delete a tag completely yet — you can only remove it from a note. So a tag with zero notes just sits there unused. That felt okay to leave for now.

c. Graphite Diamond generated code review
> **Same problem as Task 1** — see Task 1 for the full story.

## Task 4: Improve tests for pagination and sorting
a. Links to relevant commits/issues
> PR: https://github.com/jeggery469/week8ai/pull/4 (branch `task-4-pagination-tests`, commit `1e27591`)

b. PR Description
> **Problem:** The app already let you sort and page through notes and action items, but almost none of that was actually tested. Nobody had checked that sorting backwards really works, or that asking for too many items gives an error, and stuff like that.
>
> **What I did:** I wrote 11 new tests that check sorting (both directions, and by different fields), paging through results, asking for too many items at once, asking past the end of the list, and combining filters with paging.
>
> **Testing:**
> ```bash
> cd week8 && PYTHONPATH=. pytest -q backend/tests
> ```
> All 14 tests passed. I ran them 3 times in a row to make sure they weren't flaky.
>
> **Extra notes:** This branch was made separately from Task 1's branch, so it tests the app's current (looser) behavior for bad sort values, not Task 1's stricter version. If the two get combined later, one test would need a small update.

c. Graphite Diamond generated code review
> **Same problem as Task 1** — see Task 1 for the full story.

## Brief Reflection

**Quick note before the reflection:** I really tried to get Graphite's AI review working. My GitHub was connected correctly and all 4 PRs showed up in Graphite, but the account kept saying my trial was expired right away, even on a brand new account I made just to test it. Because of that, I don't have any real Graphite comments to compare to, so parts (b) and (c) below are answered honestly as "didn't happen this time" instead of made up.

a. The types of comments you typically made in your manual reviews (e.g., correctness, performance, security, naming, test gaps, API shape, UX, docs).
> When I looked over my own code, I mostly noticed things like: missing pieces (like an endpoint that should exist but didn't), letting bad input through when it should have been blocked, and places where tests were missing for important cases like sorting and paging. I also thought about small design choices, like whether to fully delete a tag or just leave it unused, and wrote down why I picked what I picked. Along the way I also found and fixed two small extra bugs that weren't really part of any single task, like a Windows file-cleanup issue and some junk files that got accidentally saved to git.

b. A comparison of **your** comments vs. **Graphite's** AI-generated comments for each PR.
> Didn't happen this time — see the note above. Graphite never actually reviewed anything because of the account bug.

c. When the AI reviews were better/worse than yours (cite specific examples)
> Didn't happen this time — see the note above.

d. Your comfort level trusting AI reviews going forward and any heuristics for when to rely on them.
> I think an AI review would be great as a quick first check, especially for catching obvious stuff like missing validation or missing tests, since a computer can check for that kind of thing really fast and consistently. I'd trust it less for bigger judgment calls, like deciding whether a design choice actually matters for the project, since that needs more context than just looking at the code. My plan would be: let the AI review go first, use it like a checklist, and then still read through the code myself for anything tricky. One thing this assignment taught me that I didn't expect: sometimes the hardest part isn't the code review itself, it's just getting the tool to actually work. I spent way more time fighting Graphite's account/billing bug than I spent writing any of the actual code.


