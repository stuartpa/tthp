# Changelog

## 2.0.1 - 2026-12-28

- Support search-only replay with an incompleteness warning, and read-only checks from an attached ZIP.
- Verify new events by direct ID read-back before reporting them saved; default the home to `Documents/TTHP`.

## 2.0.0 - 2026-12-28

- First release built and published by the plugin factory, with version reporting and packaged release notes.
- Generic TTHP skill: Top of Mind, Timeline and Hygiene into owner-ordered Priorities, with numbered swim lanes and POMs, forum pages and rollovers.
- Every change is saved as a new append-only event file in a folder the owner controls; snapshots are verified caches and nothing is overwritten.
- Offline helper `scripts/tthp_store.py` (init, replay, create-event, create-snapshot, render) with a self-test.
