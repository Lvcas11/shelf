---
id: D-0001
title: Version the file format (C2) before adding tags (C1)
status: accepted
decided_on: 2026-12-05
---

# D-0001: Version the file format (C2) before adding tags (C1)

## Context

C1 (tag books) and C2 (version the shelf file format) both change how books are
stored, so they conflict and one must go first.

Evidence in the code:

- `tests/test_store.py` (`test_the_file_is_a_json_list_of_books`) pins the exact
  stored fields of a book and that the file is a bare JSON list. C1 adds a field
  and C2 wraps the list in an object, so both must change this test.
- `Book.from_dict` in `shelf/models.py` is `cls(**data)`. A copy of `shelf` that
  doesn't know a field crashes with a `TypeError` traceback when it reads one.

## Options considered

1. **C1 first.** Tags ship sooner, and C2's version 2 includes tags from day one,
   so there is only one migration. But version 1 then has two shapes (with and
   without tags), and an older copy reading a tagged file crashes.
2. **C2 first.** The file gets a version before anything else changes. An older
   copy fails with `unsupported shelf file version`, not a traceback. C1 becomes
   version 3 with its own migration.

## Decision

Option 2: C2 first, then C1.

## Consequences

- C2 introduces `SCHEMA_VERSION = 2` in `shelf/models.py` and a test that fails
  when a `Book` field changes without bumping it.
- C1 must bump `SCHEMA_VERSION` to 3, load version 1 and 2 files with
  `tags = []`, keep the pinned-fields tests for versions 1 and 2, and add one
  for version 3.
- C1 does not start until C2 is merged.

## Clarification (2026-12-06)

"C1 does not start until C2 is merged" means C1 does not *merge*, and does not
start the version 3 migration, until C2 is merged. C1 may build tags against
today's format in parallel with C2 (Lab 6), then merge `origin/main` and adapt.
The decision itself (C2 before C1) is unchanged.
