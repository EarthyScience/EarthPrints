---
name: pr-description
description: Write or rewrite an EarthPrints pull request description. Use whenever opening a pull request, editing a PR body, or when asked to describe, summarise or "write up" a change for review.
---

# PR description

The reviewer can read the diff. The description says what the diff cannot: why the change exists, what was tried and rejected, what it looks like, and how it was checked.

## Shape

1. **First line:** `Closes #N.` or which issue it is part of, and any merge order ("Merge after #170").
2. **Why, in two or three sentences.** The problem as the user meets it, or the reviewer comment that asked for it, quoted.
3. **Screenshots** of every visible change (use the `pr-screenshots` skill). One line of caption per image saying what to look at.
4. **Methods tried**, when the change rests on analysis or a choice between approaches: what was compared, on which data, and the result, with numbers. Link the note in `knowledge-base/` instead of repeating it. Name what was rejected and why.
5. **Decisions for the reviewer:** anything you chose that they might choose differently, as a short question.
6. **Tested:** commands and results (`npm test` count, `tsc`, lint errors), stores checked (`check-stores` output), values compared against `main` or an independent read.
7. **Not tested:** name it. Leaving it out reads as tested.

## Leave out

- A file-by-file list of what changed. GitHub shows it.
- Restating the title, or what a reader sees in the code at a glance.
- Selling ("robust", "seamless", "comprehensive"), and em dashes.
- Headings for sections with one line in them.

## Before posting

- Every number matches its source (test output, the research note, the code).
- Every image loads.
- `@` only real logins you mean to notify; ask before tagging a reviewer.
- Write it to a file and use `gh pr create --body-file` / `gh pr edit --body-file`, so quoting cannot break it.
