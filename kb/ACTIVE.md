# ACTIVE

Work in flight. A snapshot: check GitHub and the code for the live state.

## Current objective

Make storage robust before adding features: version the file format (C2),
then tags (C1), on the way to book clubs (S7).

## Next step

Get PRs #3 and #4 reviewed and merged, then start C2 (its GitHub issue is
created in Lab 5).

## Active tracks

| Track | Issue | PR | State | Next gate |
| --- | --- | --- | --- | --- |
| S1 Filter list by status | #1 | #3 | In review | Review and merge |
| S6 Validate add input + Stop gate | — (catalog S6) | #4 | In review | Review and merge |
| S2 Search by title or author | #2 | — | Not started | Write failing tests |
| C2 Version the file format | — (catalog C2) | — | Next | Issue created in Lab 5 |
| C1 Tag books | — (catalog C1) | — | Waiting on C2, see [D-0001](decisions/D-0001-storage-change-order.md) | C2 merged |

## Blockers

- Nobody on the project can merge pull requests yet: #3 and #4 wait for a reviewer.

## Links

- Decisions: `kb/decisions/`
- Issue catalog (S1–S7, C1, C2): `practice/issues/en.md` in the course repository
- Contract for agents: `AGENTS.md`
