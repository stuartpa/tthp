# Changelog

## 3.3.1 - 2027-01-01

- Backfill a verified checkpoint after each accepted batch, offer to save one after a complete read-only replay, and stop on snapshot conflicts or renames.
- Treat unsupported newer event schemas and missing manifest files as incomplete reads, preserving the verified checkpoint and blocking writes.

## 3.3.0 - 2027-01-01

- Use `HY<n>` for Hygiene IDs, retaining numbering and accepting legacy `H<n>` references without rewriting historical events or snapshots.
- Keep `HY:` as the Hygiene capture prefix; redirect `H:` without creating an item.

## 3.2.0 - 2026-12-30

- Save a verified Markdown snapshot after every successful write, with a rendered page and canonical JSON integrity, while retaining legacy JSON snapshot and schema 1/2 event compatibility.
- Read the latest checkpoint first, look up exact filenames, retry cloud opens and show a labelled incomplete view when later files are unreadable; block writes until the read succeeds.
- Persist the TTHP home and excluded abandoned path, and prefer OneDrive cloud retrieval.
- Handle checkpoint ID conflicts, covered unread files and snapshot-only reads; show incomplete item views and migrate missing settings on the next accepted write.
- Select head-indexed snapshots lazily while retaining older filenames and latest-head compatibility.

## 3.1.0 - 2026-12-29

- Add a machine-readable command vocabulary as the source for capture-prefix parsing, read-only help and the generated vocabulary section in SKILL.md.
- Add `TTHP help`, `TTHP ?`, `what can I say?` and prefix-specific help; support `TOM:`, `TL:`, `HY:`, `P:`, `SL:`, `MEM:`, `IDEA:`, `READ:` and `POD:` captures. Commas remain part of item text.
- List retired POM phrases with a MEM redirect; parsing and help do not write events.

## 3.0.0 - 2026-12-29

- New numbered collections: Memory (`MEM0001`), Idea (`IDEA0001`), Read (`READ0001`) and Listen/Watch (`POD0001`), each with create, update and log operations, a dated log and optional linked priorities and swim lanes.
- A memory is a proposal until the owner accepts it, may be a runbook, and is only ever replaced by a newer memory that supersedes it.
- POMs are retired: new `pom.*` events are rejected with a pointer to MEM. Existing POMs replay unchanged, are hidden from the live page and can be shown on request.
- Event schema 2: 3.0.0 writes `schema_version` 2 and still replays schema 1 histories unchanged. The bump lets replay tell 2.x POM history from new POM events, and makes 2.x skip (with a warning) events it cannot apply. State and snapshot files stay at schema 1. Upgrade every device together.
- The live page adds Ideas, Read, Listen/Watch and Memories before Notes; the footer reports the next SL, MEM, IDEA, READ and POD numbers instead of the next POM.
- `pom_timebox_minutes` is no longer a default setting; existing values are tolerated.

## 2.0.1 - 2026-12-28

- Support search-only replay with an incompleteness warning, and read-only checks from an attached ZIP.
- Verify new events by direct ID read-back before reporting them saved; default the home to `Documents/TTHP`.

## 2.0.0 - 2026-12-28

- First release built and published by the plugin factory, with version reporting and packaged release notes.
- Generic TTHP skill: Top of Mind, Timeline and Hygiene into owner-ordered Priorities, with numbered swim lanes and POMs, forum pages and rollovers.
- Every change is saved as a new append-only event file in a folder the owner controls; snapshots are verified caches and nothing is overwritten.
- Offline helper `scripts/tthp_store.py` (init, replay, create-event, create-snapshot, render) with a self-test.
