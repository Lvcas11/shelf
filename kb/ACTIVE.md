# ACTIVE

Work in flight. A snapshot: check GitHub and the code for the live state.

## Current objective

Make storage robust before adding features: version the file format (C2),
then tags (C1), on the way to book clubs (S7).

## Next step

Run tracks A, B and C in parallel (Lab 6), with the kickoff prompts in
`kb/kickoffs/`. Plan and priorities: [kb/tracks.md](tracks.md).

## Active tracks

| Track | Issue | PR | State | Next gate |
| --- | --- | --- | --- | --- |
| 0 · Land open PRs (S1, S6) | #1, #9 | #3, #4 | In review | Review and merge, before C1 |
| C · File version (C2) | #11 | — | Ready, kickoff `kb/kickoffs/c2.md` | Merge first of the storage pair, see [D-0001](decisions/D-0001-storage-change-order.md) |
| B · Tags (C1) | #10 | — | Ready, kickoff `kb/kickoffs/c1.md` | Merge after C2, S1 and S6 |
| A · New commands (S4, S5, S2, S3) | #7, #8, #2, #6 | — | Ready, kickoff `kb/kickoffs/a.md` | Merge any time |
| S7 · Book clubs | #12 | — | Not ready | A human picks an option |

## Blockers

- Nobody on the project can merge pull requests yet: #3 and #4 wait for a reviewer.

## Links

- Decisions: `kb/decisions/`
- Issue catalog (S1–S7, C1, C2): `practice/issues/en.md` in the course repository
- Contract for agents: `AGENTS.md`
