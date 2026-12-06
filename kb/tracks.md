# Tracks

Planned 2026-12-06 from issues #1–#12. A track is work that one session does in
one worktree without editing files another track owns. One issue, one PR.

## Tracks

| Track | Issues | Owns (files it may edit) | Merge constraints | Priority |
| --- | --- | --- | --- | --- |
| 0 · Land open PRs | #1 S1 (PR #3), #9 S6 (PR #4) | already written: `commands/list_books.py`, `commands/add.py`, `tests/test_cli.py`, `scripts/stop_gate.py` | Human review and merge. Must merge before C1. | (3+5+5)/1 = **13** |
| C · File version | #11 C2 | `shelf/store.py` (`load`, `save`), `shelf/models.py` (`SCHEMA_VERSION`), `tests/test_store.py`, a v1 fixture under `tests/` | Merges first of the storage pair (D-0001). | (2+5+8)/3 = **5.0** |
| B · Tags | #10 C1 | `shelf/models.py` (`tags`, `__str__`), `shelf/store.py` (`add`), `commands/add.py`, `commands/list_books.py`, `tests/test_store.py`, `tests/test_cli.py` | After C2, S1 and S6. Merge `origin/main` and adapt to schema version 3. | (5+3+2)/5 = **2.0** |
| A · New commands | #7 S4, #8 S5, #2 S2, #6 S3, in that order | new files only: `commands/export.py`, `remove.py`, `search.py`, `stats.py` and their `tests/test_*.py`; plus `Store.remove` in `shelf/store.py` for S5 | Can merge at any time, in any order with B and C. | (5+2+1)/5 = **1.6** |

Priority = (business value + time criticality + risk reduction) / effort, each
scored 1, 2, 3, 5 or 8.

### Why these scores

- **Track 0.** Value 3: two finished features. Criticality 5: C1 can't merge before them. Risk 5: landing them removes C1's textual conflicts in `add.py` and `list_books.py`. Effort 1: the code exists, only review and merge remain.
- **C · C2.** Value 2: users see nothing new. Criticality 5: C1 waits for it (D-0001). Risk 8: without a version, an older `shelf` crashes on a newer file (`Book.from_dict` is `cls(**data)`). Effort 3: load, save, a migration and fixtures.
- **B · C1.** Value 5: tags are the first step towards book clubs (S7). Criticality 3: it's the objective in `kb/ACTIVE.md`, but nothing else waits for it. Risk 2: it adds a field, it doesn't remove a risk. Effort 5: six files plus the version 3 migration.
- **A · S4, S5, S2, S3.** Value 5: four user-visible commands. Criticality 2: nothing waits for them. Risk 1: new files only. Effort 5: four small issues done one after the other.

## Merge order

An arrow means "merges before".

```mermaid
flowchart LR
  PR3["PR #3 · S1 #1"] --> C1["C1 #10 tags"]
  PR4["PR #4 · S6 #9"] --> C1
  C2["C2 #11 file version"] --> C1
  C1 -.-> F["follow-up: export includes tags"]
  A["Track A: S4 #7, S5 #8, S2 #2, S3 #6"]
```

Track A has no arrows: it merges whenever it's ready.

## Shared contracts to watch

- **Stored file format:** C2 and C1 both change it. Order fixed by [D-0001](decisions/D-0001-storage-change-order.md).
- **`shelf/store.py`:** C2 rewrites `load`/`save`, C1 changes `add`, S5 adds `remove`. `remove` must go through `load()`/`save()` so it stays versioned.
- **The book line (`Book.__str__`, `models.py:37`):** C1 adds tags to it. Books without tags print as before, so S2 and S5 output stays valid.

## Not tracks

- **#12 S7:** not ready. Needs a human to pick an option first. No implementation plan.
- **Follow-up after C1:** "export includes tags" (S4 leaves tags out of scope). File it when C1 merges.
