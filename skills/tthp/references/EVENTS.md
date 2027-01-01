# TTHP events reference (schema 2)

Read this before writing an event, rolling over, recovering, or replaying by hand. `scripts/tthp_store.py` implements exactly these rules.

## 1. Event file

| Field | Required | Meaning |
|---|---|---|
| `schema_version` | yes | `2` for every new event. `1` events written by 2.x remain valid history. |
| `event_id` | yes | A new random UUID; also part of the file name. |
| `timestamp` | yes | UTC ISO 8601 ending in `Z`, later than the newest existing event. |
| `operation` | yes | One operation from section 4. |
| `target` | yes | Always `tthp`. |
| `payload` | yes | A JSON object whose contents depend on the operation. |
| `precondition` | no | `{"head_event_id": "<newest event_id you read>"}`; reveals two devices writing at once. |
| `integrity` | no | `{"algorithm": "sha256", "canonical_json": "sort_keys=true,separators=(comma,colon),ensure_ascii=false", "digest": "<hex>"}` |

File name: `tthp-event-<YYYYMMDDTHHMMSSZ>-<event_id>.json` in `Events/`. Readers accept any `.json` file in `Events/` or its subfolders, so older names keep working.

**Schema versions.** 3.0.0 bumped the event schema to 2; state and snapshot files stay at `schema_version` 1. Schema 1 events replay exactly as under 2.x, including `pom.*`. In schema 2 events `pom.*` is rejected, and the `memory.*`, `idea.*`, `read.*` and `pod.*` operations are rejected in schema 1 events. The bump is what lets replay tell POM history from new POM events, and it makes 2.x skip, with a warning, events it cannot apply.

**Integrity.** The digest is SHA-256 over the UTF-8 bytes of the event without its `integrity` member, serialized with keys sorted at every level, `,` and `:` separators with no spaces, and non-ASCII characters kept as they are (Python: `json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False)`). Only write `integrity` when code computed it. An event without it is accepted; an event whose digest does not match is skipped, because its content changed after it was written.

## 2. State

The bootstrap's `payload.state` is the starting state. Replay derives `next_sl`, `next_pom` (legacy) and `applied_event_ids`. The next MEM, IDEA, READ and POD numbers are computed from the lists, not stored.

| Key | Type | Notes |
|---|---|---|
| `schema_version` | 1 | |
| `owner` | text | The owner's name or address. |
| `cycle` | number | Cycle of the master page `TTHP`. |
| `priorities`, `top_of_mind`, `timeline`, `hygiene` | lists | Items below; list order is display order. |
| `swim_lanes`, `poms` | lists | Items below; `poms` is legacy. |
| `memories`, `ideas`, `reads`, `pods` | lists, optional | Items below; each list appears with its first item. |
| `notes` | list | `{"date", "text", "page"?}`; plain strings from older data show as undated. |
| `settings` | object | See SKILL.md section 8. |
| `historical_max_pom`, `highest_allocated_sl` | numbers | Highest numbers used before this TTHP began (0 if none). |
| `highest_allocated_mem`, `_idea`, `_read`, `_pod` | numbers, optional | The same for the four collections. |
| `pages` | list, optional | Forum pages `{"name": "TTHP <forum>", "cadence", "cycle", "next_occurrence"?, "countdown"?, "links"?, "people"?}`, and optionally metadata for `TTHP` itself. |
| `rollovers` | list, optional | `{"page", "closed_cycle", "date", "snapshot_ref"?}` |
| `rejected_events` | list, optional | `{"event_id", "operation", "reason"}` for events that replay could not apply. |

Item fields (extra fields are kept):

| Collection | ID | Fields |
|---|---|---|
| priorities | `P<n>` | `text`, `status` (`open`, `blocked`, `waiting`, `risk`, `done`), `origin` (`ToM`, `TL`, `Hyg`, `Decision`), `owner`, `due`, `swim_lane_id`, `waiting_on`, `links`, `page`, `completed_on`, `archived_cycle` |
| top_of_mind | `TOM<n>` | `text`, `status` (`active`, `blocked`, `waiting`, `risk`, `done`), `source`, `captured_on`, `links`, `page`, `completed_on`, `archived_cycle` |
| timeline | `TL<n>` | `text`, `date` (`YYYY-MM-DD`, `YYYY-MM` or `?`), `confirmed`, `status`, `links`, `page`, `completed_on`, `archived_cycle` |
| hygiene | `HY<n>` | `text`, `cadence` (`daily`, `weekly`, `fortnightly`, `monthly`, `quarterly`), `grade` (`A`–`F`, `?` or null), `last_checked`, `page` |
| swim_lanes | `SL<n>` | `name`, `status` (`active`, `parked`, `done`), `goal`, `owner`, `next_action`, `links`, `priority_ids`, `created_on`, `log` (`[{"date", "text"}]`) |
| memories | `MEM<nnnn>` | `text`, `created_on`, `links`, `priority_ids`, `swim_lane_ids`, `log`, `runbook` (true or false), `supersedes`, `superseded_by` |
| ideas | `IDEA<nnnn>` | `text`, `status` (`open`, `exploring`, `adopted`, `parked`, `dropped`), `created_on`, `links`, `priority_ids`, `swim_lane_ids`, `log` |
| reads | `READ<nnnn>` | `text` (the owner's note), `title` (verified, else `?`), `status` (`queued`, `in progress`, `done`, `dropped`), `created_on`, `links` (URL), `priority_ids`, `swim_lane_ids`, `log` |
| pods | `POD<nnnn>` | As reads; podcasts and short video clips. |
| poms (legacy) | `POM<n>` | `title`, `started_on`, `timebox_minutes`, `swim_lane_id`, `priority_id`, `outcome`, `runbook` (true or false), `links`, `log` |

An item without `page` belongs to the master page `TTHP`. The four collections and swim lanes appear only there. `<nnnn>` is at least four digits, zero-padded.

## 3. Replay

1. Discover every `.json` file in `Events/` and its subfolders. Start from the latest usable snapshot (section 5) and open only events not covered by its manifest; otherwise read every event. Skip, with a warning, any file that is not valid JSON, is not a schema 1 or 2 event, or fails its integrity check. Retry failed opens as in SKILL.md; unread files block writes.
2. Identical copies of one `event_id` count once. Different content under one `event_id`: apply none of them, and warn.
3. Sort by `timestamp` (compared as times, not text), then by `event_id`.
4. Without a usable snapshot, the earliest `bootstrap.initialize` is the bootstrap. With no bootstrap at all, stop. Later bootstraps, and events older than the bootstrap, are rejected.
5. Start from the snapshot state and its processed IDs, or the bootstrap state, computing `next_sl` and `next_pom` and setting `applied_event_ids` to the bootstrap's ID.
6. Apply each later event to a copy of the state. If any rule in section 4 fails, the whole event (a whole `batch` included) is rejected: the state is unchanged and `{"event_id", "operation", "reason"}` is appended to `rejected_events`. Otherwise the copy becomes the state, the counters are recomputed and the ID is appended to `applied_event_ids`.
7. If an event's `precondition.head_event_id` is not the event processed just before it, warn that two devices wrote at about the same time; the event is still applied if it is valid.

For Hygiene, map legacy `H<n>` IDs to `HY<n>` in bootstrap and snapshot state after integrity verification, and resolve both forms in event references. Compare older snapshots against normalized replay state. Never rewrite historical events or snapshots; new snapshots and rendered output use `HY<n>`. Preserve the numbers, so after `H4` the next ID is `HY5`.

Counters: `next_sl = max(highest_allocated_sl, every SL number) + 1` and `next_pom = max(historical_max_pom, every POM number) + 1` (legacy). MEM, IDEA, READ and POD: `max(highest_allocated_<prefix>, every number in that list) + 1`, written with four digits. Other IDs take the next free number in their own list. Numbers never go down and are never reused, because nothing is ever deleted.

## 4. Operations

`day` is the date part of the event's timestamp. `collection` is one of `priorities`, `top_of_mind`, `timeline` or `hygiene`.

| Operation | Payload | Effect and rules |
|---|---|---|
| `bootstrap.initialize` | `state`, optional `provenance` | First event only. |
| `tom.add` | `text`, optional `source`, `captured_on`, `page`, `links` | Adds `TOM<n>` with status `active`; `captured_on` defaults to `day`. |
| `priority.add` | `text`, optional `origin`, `owner`, `due`, `swim_lane_id`, `page`, `links`, `status` | Adds `P<n>` at the end; `origin` defaults to `Decision` and `status` to `open`. |
| `timeline.add` | `text`, optional `date`, `confirmed`, `page`, `links` | Adds `TL<n>`. Never invent the date. |
| `hygiene.add` | `text`, optional `cadence`, `grade`, `last_checked`, `page` | Adds `HY<n>`. |
| `note.add` | `text`, optional `date`, `page` | Appends a note; `date` defaults to `day`. |
| `item.strike` | `collection`, `id`, optional `completed_on` | Sets status `done`; `completed_on` defaults to `day`. Not for hygiene; rejected if already struck. |
| `item.status` | `collection` (not hygiene), `id`, `status`, optional `waiting_on` | Sets any status except `done`; also reopens a struck or archived item. |
| `item.update` | `collection`, `id`, `changes` | Merges `changes`; cannot change `id`, `status`, `completed_on` or `archived_cycle`. |
| `hygiene.grade` | `id`, `grade`, optional `last_checked` | Grade `A`–`F` or `?`; `last_checked` defaults to `day`. |
| `priority.reorder` | `ids`, optional `page` | `ids` lists every open (not struck, not archived) priority on that page exactly once, and they take those positions in the new order. Struck items stay where they are. |
| `swim_lane.create` | `title` (or `name`), optional `id`, `goal`, `owner`, `next_action`, `links`, `priority_ids`, `status` | Creates `SL<next_sl>`. If `id` is given and is not `SL<next_sl>`, the event is rejected. |
| `swim_lane.update` | `id`, `changes` | Merges `changes` (not `id`); status must be `active`, `parked` or `done`. |
| `swim_lane.log` | `id`, `text`, optional `date` | Appends `{"date", "text"}` to the lane's `log`. |
| `memory.create` | `text`, optional `id`, `links`, `priority_ids`, `swim_lane_ids`, `runbook`, `supersedes`, `created_on` | Creates the next `MEM`. `supersedes` names a memory not yet superseded and sets its `superseded_by`. No `status`. Save only after the owner accepts the summary. |
| `idea.create` | `text`, optional `id`, `links`, `priority_ids`, `swim_lane_ids`, `status`, `created_on` | Creates the next `IDEA`; `status` defaults to `open`. |
| `read.create`, `pod.create` | As `idea.create`, plus optional `title` | Creates the next `READ` or `POD`; `status` defaults to `queued` and `title` to `?`. Put the URL in `links`; never copy the content. |
| `memory.update`, `idea.update`, `read.update`, `pod.update` | `id`, `changes` | Merges `changes` (not `id`, `supersedes` or `superseded_by`; no `status` for memories). Status must be valid for the collection. |
| `memory.log`, `idea.log`, `read.log`, `pod.log` | `id`, `text`, optional `date` | Appends `{"date", "text"}` to the item's `log`. |

For all `*.create` operations on these collections, a given `id` that is not the next free one rejects the event, as for swim lanes.

**Retired (schema 1 history only).** These replay from 2.x events and are rejected in schema 2 events:

| Operation | Payload | Effect |
|---|---|---|
| `pom.create` | `title`, optional `id`, `swim_lane_id`, `priority_id`, `timebox_minutes`, `started_on` | Creates `POM<next_pom>`. |
| `pom.update` | `id`, `changes` | Merges `changes`. |
| `pom.log` | `id`, `text`, optional `date` | Appends to the POM's `log`. |
| `page.create` | `name` (`TTHP <forum>`), optional `cadence`, `next_occurrence`, `countdown`, `links`, `people` | Adds a forum page at cycle 1. |
| `page.update` | `name`, `changes` | Merges `changes` (not `name` or `cycle`). For `TTHP` itself this stores `countdown` (`{"date", "text"}`), `links` and `cadence`. |
| `page.rollover` | optional `page` (default `TTHP`), `snapshot_ref` | Struck items on that page get `archived_cycle` set to the closing cycle; the page's cycle goes up by one; a record is added to `rollovers`. |
| `settings.update` | `changes` | Merges into `settings`. |
| `batch` | `events`: a list of `{"operation", "payload"}` | Applies the steps in order, all or nothing. No nested `batch` or `bootstrap.initialize`. |

Any other operation is rejected. References must exist: `swim_lane_id`, `priority_id`, `priority_ids`, `swim_lane_ids` (collections) and `page` (create forum pages first).

## 5. Snapshots

```json
{
  "schema_version": 1,
  "snapshot_id": "<uuid>",
  "created_at": "<UTC timestamp>",
  "source": "full replay by tthp_store.py",
  "included_event_ids": ["<every processed event, applied or rejected, in replay order>"],
  "state": {"<the replayed state>": "..."},
  "state_sha256": "<SHA-256 of the canonical state>",
  "head_timestamp": "<timestamp of the last processed event>",
  "head_event_file": "Events/<head filename>",
  "event_files": ["Events/<each discovered file covered by this checkpoint>"],
  "integrity": {"<as for events>": "..."}
}
```

File name: `tthp-snapshot-<head timestamp YYYYMMDDTHHMMSSffffffZ>-<head event ID UTF-8 hex>-<snapshot_id>.md` in `Snapshots/`. Older timestamp-only and custom filenames remain readable. The head in the filename enables lazy selection and must match the JSON. It contains a rendered page followed by `## Snapshot data` and the complete snapshot JSON in a fenced `json` block. The integrity digest covers canonical JSON, not the rendered page. Create and verify one new snapshot after each successfully verified event, including a batch; see SKILL.md for rollover and owner-requested checkpoints.

A new-format snapshot is usable as a checkpoint when it parses, its required integrity and `state_sha256` match, the state is valid, and its manifest and head timestamp are present. Choose the latest by `(head_timestamp, last included event_id)`. Discover files before using it: if a manifest file is missing, re-list, then report it as unread and block writes. Open every discovered file not in the manifest; if any precedes the checkpoint or duplicates an included event ID, obtain all historical files and replay from the bootstrap instead. Compare a snapshot against full replay when doing a full audit. Legacy `.json` snapshots remain readable; without the new manifest and head timestamp, verify them against a full replay as before: their IDs must be the exact processed prefix and their state must match at the last ID. Warn and ignore mismatches.

For cloud reads, prefer OneDrive and search the last known snapshot and head-event exact filenames first, then discover all snapshot and event files under the configured home, excluding configured paths. Retry failed opens by ID and then URL, and record files still unread. Without Python, verify the checkpoint JSON and state digests with available code, start from its state and included IDs, then validate, sort and apply the event tail according to sections 1–4; use full bootstrap replay for earlier or conflicting events. Follow the degraded-read rules below if any required file remains unread.

The checkpoint relies on the append-only history and the completeness of discovery at its creation and at the current read. SHA-256 detects accidental changes but does not authenticate a snapshot or prove the history was complete; search can miss files. If a later file cannot be opened or uses a newer unsupported schema, show only the checkpoint state as **may be incomplete**, list unread filenames and block writes until a fresh complete read succeeds. Pass each failed open as `--unread <relative filename>` and each manifest file still missing after discovery as `--missing <relative filename>` to the helper. The distinction matters: an unread covered file need not be opened again, but a missing manifest entry blocks writes. The local copy may intentionally omit covered files; discovery of missing files is the host's responsibility. Without a usable checkpoint, unread required files prevent replay.

## 6. Two devices and conflicts

Cloud folders have no transactions, so two devices can write at the same moment. Replay keeps the outcome deterministic:
- Always read fresh state immediately before writing, and set `precondition.head_event_id`.
- Put announced SL, MEM, IDEA, READ and POD numbers in the payload `id`. A clash rejects the later event instead of renumbering it, so a number the owner has seen never changes meaning.
- Item numbers (`P`, `TOM`, `TL`, `H`) are assigned at replay: if two devices add items at once, the later one takes the next number. Report IDs from the verified read-back.
- Rejected events stay in history and are listed in `rejected_events`. Tell the owner and offer to save the change again.
- Use the same skill version on every device.

## 7. Recovery

- Never edit, move or delete a file to "fix" TTHP. Every repair is a new event, such as `item.update`, `item.status` or a re-created item.
- A damaged or conflicting file is skipped and reported. Removing it is the owner's decision and action, never yours.
- If `Events/` is lost but a snapshot survives, offer (with the owner's approval) to start a new home folder whose bootstrap `state` is the snapshot's `state` without `next_sl`, `next_pom`, `applied_event_ids` and `rejected_events`, with a `provenance` naming the snapshot.
- Moving from another system: put its highest numbers in `highest_allocated_sl`, `highest_allocated_mem`, `_idea`, `_read` and `_pod` at set-up, then import its items as one `batch`.

## 8. Example bootstrap

```json
{
  "schema_version": 2,
  "event_id": "5f0e8a52-8c1b-4d43-9a6e-2b7f0c4d9e11",
  "timestamp": "2027-01-04T07:00:00Z",
  "operation": "bootstrap.initialize",
  "target": "tthp",
  "payload": {
    "state": {
      "schema_version": 1,
      "owner": "Alex Example",
      "cycle": 1,
      "priorities": [],
      "top_of_mind": [],
      "timeline": [],
      "hygiene": [{"id": "HY1", "text": "Inbox triage", "cadence": "daily", "grade": "?", "last_checked": null}],
      "swim_lanes": [],
      "poms": [],
      "notes": [],
      "pages": [{"name": "TTHP Weekly sync", "cadence": "weekly", "cycle": 1}],
      "settings": {"time_zone": "America/Chicago", "working_hours": "08:00-17:00", "top_of_mind_limit": 7},
      "historical_max_pom": 0,
      "highest_allocated_sl": 0
    },
    "provenance": {"source": "set-up conversation"}
  }
}
```
