# Kickoff · Track A · New commands: S4 #7, S5 #8, S2 #2, S3 #6

## Goal

Implement four independent issues **one after the other**, one branch and one
PR each, in this order: S4 export (#7), S5 remove (#8), S2 search (#2),
S3 stats (#6). Read each with `gh issue view <n>` before starting it.

## What I already checked (don't re-derive)

- `shelf/commands/__init__.py:18`: commands are discovered automatically. A new
  command is a new module with `register(subparsers)`; no shared list to edit.
- `shelf/models.py:8`: `STATUSES = ("to-read", "reading", "done")`.
- `shelf/models.py:37-38`: the book line, `#{id} [{status}] {title} by {author}`.
  S2 and S5 print it with `str(book)`.
- `shelf/store.py:38` `load()`, `:44` `save()`, `:61` `move()`, `:69` `find()`
  (raises `BookNotFound`, message `no book with id N`).
- `shelf/cli.py:25-36`: `ShelfError` becomes `shelf: error: …` and exit 1.
  Usage errors exit 2 through argparse.
- `tests/support.py:15`: `ShelfTestCase`, with `self.shelf(...)` to run the real CLI
  against a temporary `SHELF_PATH`.

## Do this first: prove the premise

For each issue: `python3 -m unittest` passes on a fresh branch from
`origin/main`, `python3 -m shelf --help` doesn't list the command yet, and the
failing tests exist before any code.

## Decisions already made (don't reopen)

- **D-0001** (C2 file versioning merges before C1 tags) doesn't involve you,
  but it's why you must not touch the stored format. The record is in
  `kb/decisions/D-0001-storage-change-order.md` on branch `lab-5-tracks`.
- S4 exports today's six fields only. Tags are out of scope (a follow-up after C1).
- S5 accepts id reuse; storing a counter would change the file format.
- S3 must not depend on today's date: inject the date or write fixtures with chosen timestamps.

## Scope: report, don't fix

Each issue's acceptance criteria only. **Don't touch `shelf/models.py` or
`shelf/store.py`**, except S5's `Store.remove` method, placed next to `move()`.
Don't change existing commands or their output. Report bugs outside the issue;
don't fix them.

## Repo rules that will fail the build

- `python3 -m unittest` must pass. No CI, linter or type checker exists; don't add one.
- Standard library only (`csv` is fine for S4), code that runs on Python 3.9 (this machine) and 3.10+ (the project's target).
- New files only: `shelf/commands/<name>.py` and `tests/test_<name>.py`.
- `Store.remove` must go through `load()` and `save()`, never write JSON itself,
  so it keeps working when C2 adds file versioning.
- Never skip, delete or weaken a test. Tests never touch the real `~/.shelf.json`.

## Environment

- Worktree: `git worktree add ../shelf-a -b s4-export origin/main`. For each
  next issue: `git fetch origin && git switch -c <branch> origin/main` inside
  `../shelf-a`. Branches: `s4-export`, `s5-remove`, `s2-search`, `s3-stats`.
- Use `export SHELF_PATH=/tmp/shelf-a.json` for any manual run.
- Use `python3`, not `python`.
- `kb/` and `AGENTS.md` may not exist on `origin/main` yet (PR #5 is open). This prompt is the full context you need.
- The Stop gate is not on `main` yet (PR #4). Run the tests yourself before you stop.

## Coordination with the other two tracks

- **Track C (C2, `../shelf-c2`)** changes `load()`/`save()` in `shelf/store.py`.
- **Track B (C1, `../shelf-c1`)** changes `Book`, `Store.add`, `add.py` and `list_books.py`.
- You own only new files and `Store.remove`. You can merge at any time, in any order with B and C.

## If you find yourself making design decisions, stop and report

Examples: a new output format, changing the book line, touching the stored
format, or a shared helper that other commands would need to change for.

## Done when (for each issue)

- Every acceptance criterion is met and has a test.
- `python3 -m unittest` passes, with more tests than before.
- The new tests fail when the change is reverted (stash `shelf/` and run the suite).
- One PR per issue, from its own branch to `main`, with `Closes #<n>`.

## Pushing and the knowledge base

Ask the human before every push. With their OK, push your branch and open the
PR; never merge it yourself. Don't edit `kb/` in your PR: report the new state,
and the human updates `kb/ACTIVE.md`.

## Report back

After each issue: PR URL, test count before and after, files changed. At the
end: anything you left out or are unsure about.
