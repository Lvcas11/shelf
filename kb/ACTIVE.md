# ACTIVE

Work in flight. A snapshot: check GitHub and the code for the live state.

## Current objective

Make storage robust before adding features: the file format is versioned
(C2, schema version 2 on main); tags (C1) are next, on the way to book clubs (S7).

## Next step

Review PR #15 (C1, tags, schema version 3) in a fresh session (Lab 7), then
merge it and check main by hand with `--tag`.

## Active tracks

| Track | Issue | PR | State | Next gate |
| --- | --- | --- | --- | --- |
| B · Tags (C1) | #10 | #15 | In review; merged origin/main after C2 and bumped to schema version 3 | Fresh-context review (Lab 7), then merge |
| S7 · Book clubs | #12 | — | Not ready | A human picks an option |

## Follow-ups (not tracks yet)

- #16: shelf file loading — tracebacks on malformed files and a loose version check (from C2).
- #18: line breaks in titles or authors break the Markdown export (from S4).
- Export doesn't include tags yet (S4 left them out of scope); file it when C1 merges.
- Kickoff prompts in `kb/kickoffs/` describe the state before Lab 6 (S1, S6 and `kb/` not on main). Refresh them before reusing.

## Shipped in Lab 6 (2026-12-06)

S1 (#3), S6 (#4), C2 (#14), S4 (#17), S5 (#19), S2 (#20), S3 (#21).

## Links

- Decisions: `kb/decisions/`
- Plan and priorities: [kb/tracks.md](tracks.md)
- Issue catalog (S1–S7, C1, C2): `practice/issues/en.md` in the course repository
- Contract for agents: `AGENTS.md`
