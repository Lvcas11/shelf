# shelf: contract for agents

## Read first

1. `kb/ACTIVE.md`: the current objective, the tracks in flight and their next gate.
2. `kb/decisions/`: decisions already taken. Don't reopen one without saying so.

## Map

- `shelf/cli.py`: argument parsing, error handling, exit codes.
- `shelf/commands/`: one module per command, discovered automatically.
- `shelf/models.py`: the `Book` dataclass and the valid `STATUSES`.
- `shelf/store.py`: reading and writing the shelf JSON file.
- `tests/support.py`: `ShelfTestCase`, a temporary shelf and a helper that runs the real CLI.
- `tests/test_cli.py`: one test class per command.
- `tests/test_store.py`: storage, including the exact fields stored per book.
- `kb/`: the knowledge base (state and decisions), not code.

## Commands

- Run: `python3 -m shelf --help` (each command also has `--help`).
- Test: `python3 -m unittest` from the repository root. It takes about a second.

There is no linter, type checker, build step or CI in this project. Don't
invent or run one as part of "done".

## Rules for a change

- Python 3.10+, standard library only. No new dependencies.
- A new command is a new module in `shelf/commands/` with a `register(subparsers)`
  function. Don't add it to a shared list.
- Usage errors exit with code 2 through argparse (`parser.error`); command
  failures raise `ShelfError` and exit with code 1.
- Tests never touch the real `~/.shelf.json`: use `ShelfTestCase`, which points
  `SHELF_PATH` and `HOME` at a temporary folder. When you try the CLI by hand,
  set `SHELF_PATH` to a temporary file too.
- Changing the stored fields of a book is a file format change: follow D-0001.
- Write the failing test first. Never skip, delete or weaken a test to make the
  suite pass; tests in an issue's acceptance criteria are the specification.

## Done means

- `python3 -m unittest` passes, and the Stop gate (`scripts/stop_gate.py`) passes
  where it is installed.
- Every new behavior has a test that fails when the change is reverted.
- The issue's acceptance criteria are met, and the pull request closes it with
  `Closes #N`.
- `kb/ACTIVE.md` reflects the new state of the track.
