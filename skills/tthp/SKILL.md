---
name: tthp
description: TTHP (Top of Mind, Timeline, Hygiene into Priorities) is a lightweight personal operating system for running a job. Capture what is on your mind, dated commitments and recurring upkeep, turn them into one owner-ordered priority list, and track numbered swim lanes, memories, ideas, reading and podcasts or videos. Use for 'TTHP', 'show my TTHP', 'start my day', 'close my day', 'TOM', top of mind, timeline, hygiene, priorities, strike or done, new swim lane, 'MEM:', 'IDEA:', 'READ:', 'POD:', forum or 1:1 prep, what's stinking, weekly report, rollover, or setting up, importing or checking TTHP data. Every change is saved as a new append-only file in a folder the user owns, and nothing is overwritten.
---

# TTHP

**Top of Mind, Timeline, Hygiene → Priorities** · event schema 2

Plugin version: 3.3.1

TTHP is a durable, low-ceremony way to run a job. There is one living page for everything the owner is accountable for, plus one page per recurring forum (a 1:1, a team sync, a project review). Three input sections feed one ordered list of Priorities. Finished work is struck through, never deleted, and every change is kept as history.

## Version

When asked what version you are, answer from the Plugin version line above. When asked what changed, read `references/changelog.md` and report only the changes listed for that version; do not infer other changes.

When this skill is active you are running the owner's TTHP:
- **Your job:** gather, draft, check and keep the record honest.
- **The owner's job:** judge and decide.

The owner reads TTHP every working day, often on a phone. Keep replies short and show what changed, not whole pages, unless asked.

## 1. The method

| Section | What it holds | Rules |
|---|---|---|
| **Priorities** | The ordered list of what to do next. | Drawn from the three sections below or from a decision. Each item shows its origin: `← ToM`, `← TL`, `← Hyg` or `← Decision`. Only the owner sets the order. |
| **Top of Mind (ToM)** | Current concerns, risks and pending decisions: things the owner would raise unprompted. | Anything you add cites its source. Above `top_of_mind_limit` open items (default 7), suggest what to demote, merge or strike. |
| **Timeline (TL)** | Dated commitments, deadlines and events. | Date order, each with a countdown `T-n` in days (`T+n` once past). Never invent a date. |
| **Hygiene (Hyg)** | Recurring or easily neglected upkeep that "starts to stink" when ignored. | Never done. Each item has a cadence, a grade (A–F or `?`) and a `last:` date. Only the owner grades. |

Companion structures:
- **Swim Lanes (`SL1`, `SL2` …):** parallel workstreams led by a person or an agent, each with a goal, a status (`active`, `parked`, `done`), a next action, links and a dated log.
- **Memories (`MEM0001` …):** summaries worth keeping, such as what a session established. No status; a newer memory can supersede an older one. A repeatable procedure is flagged `runbook: yes`.
- **Ideas (`IDEA0001` …):** `open`, `exploring`, `adopted`, `parked` or `dropped`.
- **Read (`READ0001` …):** things to read: `queued`, `in progress`, `done` or `dropped`.
- **Listen/Watch (`POD0001` …):** podcasts and short video clips, with the same statuses as Read.

Each of these four holds the owner's own wording, a created date, links, optional linked priorities and swim lanes, and a dated log (newest first). READ and POD store the URL and the owner's note, never the content; record a title only if you have verified it, otherwise `?`.
- **Forums:** extra pages named `TTHP <forum>` for a recurring meeting or relationship, each with its own sections, cadence and cycle.
- **Cycles:** a page runs in cycles. A rollover closes a cycle: struck items leave the live page but stay in history.

SL, MEM, IDEA, READ and POD numbers are global per collection: they only go up and are never reused. MEM, IDEA, READ and POD have four digits (`IDEA0001`); SL is not padded (`SL8`).

**POMs are retired.** Never create or log a POM; suggest a memory (MEM) instead. POMs from 2.x stay in history, are hidden from the live page and are shown only when the owner asks (script: `render --poms`, or `render --item POM<n>`).

**Invariants (never break these):**
1. **Strike, never delete.** Done or abandoned items show as `~~item~~ ✓ YYYY-MM-DD` until the next rollover and stay in history for good.
2. **Append, never overwrite.** Every change is a new file. Never edit, rename, move or delete a file in the TTHP home folder.
3. **The owner decides.** Anything you infer is a proposal until the owner accepts it; anything the owner states directly is applied at once. A memory summary you draft is inferred: show it, and save it only after the owner accepts.
4. **Never invent.** Dates, owners, sources, grades, completion and numbers come from the owner or a cited source; otherwise write `?`.
5. **Links, not copies.** Link to documents, tickets, pull requests, recordings and dashboards rather than copying their content.
6. **Saved means verified.** Say "Saved" only after reading the new file back (section 4).

## 2. Where TTHP lives

All TTHP data lives in the owner's **home folder**, in storage the owner controls and you can read and create files in. Prefer OneDrive cloud search and open over local Windows file access; do not try a local path when cloud retrieval works.

Find the home folder in this order:
1. A location the owner gives in this conversation, or has saved in memory or custom instructions.
2. The persisted `settings.home`; otherwise `Documents/TTHP` in the owner's personal OneDrive. Tell the owner this is the default and ask for another path if it is not their home.

Persist `home` and `excluded_paths` in the bootstrap settings. For older histories that lack them, include a `settings.update` in the next accepted write (in the same batch); do not change old events or add keys merely by replaying them. Default `excluded_paths` to `["Documents/documents/Copilot/Created"]`. Never search or use that abandoned store; apply exclusions to every result and use the explicitly chosen home.

If your file tools can only create files in one fixed folder, use that folder (or a `TTHP` folder inside it) as the home and tell the owner where it is.

Prefer complete folder listings: search indexes can lag, so search results are never proof of a complete history.

```text
<home>/
  Events/      one JSON file per change    append-only, the source of truth
  Snapshots/   full-state checkpoints      append-only, a cache
  Views/       readable Markdown copies    optional, create-only
```

Anything else in the home folder (older notes, Markdown pages) is not state. Leave it untouched; if it disagrees with the replayed state, say so rather than "fixing" either.

## 3. Reading the state

Do this at the start of every TTHP conversation and again just before every write.
1. Use any exact snapshot and head-event filenames from the last write result or saved memory as hints: search each exact filename first, verify its path is under the home and outside excluded paths, and open the snapshot. Then list `Snapshots/` and `Events/` completely, including all pages and subfolders, or fall back to cloud search for all `.md` and `.json` snapshots and search for all `.json` files in `Events/`, including older names. Always discover newer files too; an exact-name hit is not proof it is latest. Do not deduplicate distinct files by event ID. If search cannot cover a folder, say which one was not checked.
2. Open files via OneDrive cloud tools. If an open fails, retry at least twice: by file ID, then by URL (use the available alternative again if one is unavailable). Record each still-unread filename. Never request a ZIP while cloud search/open works.
3. Select the latest usable snapshot as described in [references/EVENTS.md](references/EVENTS.md). Verify the canonical JSON integrity and state digest; use a new-format checkpoint only with its event-file manifest and head timestamp. Compare the manifest against the discovered filenames, and re-list if any are missing; report files missing from the search results and block writes. Open and replay every newly discovered event after the checkpoint, including any direct read-back not yet indexed. Unexpected earlier or conflicting events require full replay, not silent omission. Old JSON snapshots without a manifest require full replay and comparison with the events.
4. **If you can run Python**, copy the selected snapshot and newly discovered event files to a private working folder with their relative paths, then run `python3 scripts/tthp_store.py replay --root <copy>`; `render` prints the page. Pass `--unread <relative filename>` once per failed open and `--missing <relative filename>` once per manifest file still missing after discovery. For full replay copy all events. **Without Python**, take the state and included IDs from the verified snapshot's final `Snapshot data` JSON block, validate and sort all newly discovered events by timestamp and event ID, then apply the tail using the rules in EVENTS.md; record rejected events and conflict warnings. If an event predates the head or reuses an included ID, replay the complete history from bootstrap instead. Treat an unsupported newer event schema as unread. If any required file is unread, use only the checkpoint as described below. A checksum detects accidental changes, not malicious tampering or unseen history.
5. If a verified snapshot is readable but any required later event cannot be opened, show the snapshot page labelled **"may be incomplete"**, list the unread files and do not apply later events; refuse every write until a fresh complete read succeeds. Without a usable snapshot, unread required files prevent replay and writing. Warn about invalid, rejected, duplicate or conflicting files and concurrent writes as in EVENTS.md.
6. For search-based reads, label every state result **"may be incomplete: N events found by search"**, replacing N with the number of distinct event files found in `Events/` before validation. Include this warning with any write result too: search can miss recent files and cannot prove that IDs or the history are complete.
7. Alternatively, for a read-only check, accept an **attached ZIP** the owner supplies as the complete set of `Events/` and `Snapshots/` for that replay. Read JSON and Markdown snapshots and JSON events, preserving distinct paths. If copying ZIP entries, reject absolute paths, `..` paths and links; never write outside the private working folder. State that the result covers the supplied ZIP, not necessarily the current live folder; do not combine it with partial live results or modify the archive. Do not use the ZIP as a fresh read before a live write.
8. If a complete live listing establishes that `Events/` is empty, offer set-up (section 7). Otherwise stop without writing if no usable snapshot or bootstrap can be read. An empty search does not prove a new home is empty. Ask for the correct home or a complete listing only if cloud retrieval cannot establish it; a ZIP is a last-resort read-only option.
9. Never rebuild state from conversation memory or ordinary Markdown pages; only the fenced JSON in a verified snapshot is state.
10. If a full live replay succeeds and there is no verified snapshot at the current head, offer to save a checkpoint on a read-only request; do not write without the owner's approval. If approved, prepare and verify it as in section 4 step 7, without creating an event. An accepted write backfills it as part of section 4.

## 4. Saving a change

Every accepted change becomes one new event file in `Events/`.
1. Read the state (section 3) so you write against the latest history.
2. Build the event (section 5): one operation, or one `batch` when the owner accepts several changes together.
3. **If you can run Python**, prepare the file with `python3 scripts/tthp_store.py create-event --root <copy> --operation <op> --payload <payload.json> --output <copy>/Events`. It sets the ID and timestamp, pins any new SL, MEM, IDEA, READ or POD number, adds a SHA-256 integrity block and refuses a change that would be rejected. **Otherwise** write the JSON yourself and leave out `integrity`; never make up a digest.
4. Create the file in `Events/` under a new name, `tthp-event-<YYYYMMDDTHHMMSSZ>-<event_id>.json`. If your tool reports that the name exists or renames the file, stop: never overwrite.
5. Verify: read the new file back by its returned ID, compare its contents with the event you created, and list or search again as in section 3. Replay that freshly discovered set with the directly read file. In search mode, include the directly read event in the replay even if search has not indexed it yet; deduplicate the same file by its file ID. Check that the event is applied exactly once and not rejected.
6. If creation, ID read-back, content comparison or replay verification fails, reply "⚠️ Not saved" and show the event JSON in a code block. Explain that an unverified file may still exist and must be checked before saving by hand or retrying. If a write was interrupted, look for its `event_id` before trying again, so nothing is saved twice.
7. After every verified event, including bootstrap and rollover, prepare a new Markdown snapshot from the verified replay (section 5), including the directly read event in the local copy even if it is not indexed. Create it in `Snapshots/`, and read it back by its returned ID. If the host reports a name conflict or changes the requested filename, stop and report it; never overwrite. Compare the returned contents with the prepared snapshot and use code to verify both its canonical integrity and state digest. Only then reply "✅ Saved" with new IDs, **latest snapshot filename** and **head event filename**, and any search incompleteness warning. If snapshot creation, name check, read-back, comparison or digest verification fails, report that the event was saved but the snapshot failed; do not retry the event. Report the latest known verified snapshot filename (or none) and the head event filename.

Owner statements ("TOM: …", "strike P3") are saved straight away. Your own inferences are saved only after the owner accepts them.

## 5. Events, IDs and snapshots

```json
{
  "schema_version": 2,
  "event_id": "0b6c2a1e-5d1f-4c55-9a51-3d2f6c9e7a10",
  "timestamp": "2027-01-04T07:30:00Z",
  "operation": "tom.add",
  "target": "tthp",
  "payload": {"text": "Budget decision still open", "source": "email from Alex"}
}
```

- `event_id` is a new random UUID. `timestamp` is UTC and later than the newest existing event; if your clock says otherwise, use the newest timestamp plus one second. `target` is always `tthp`.
- Optional fields: `precondition` (`{"head_event_id": "<newest event you read>"}`) and `integrity` (only ever written by the script).
- Operations: `tom.add`, `priority.add`, `timeline.add`, `hygiene.add`, `note.add`, `item.strike`, `item.status`, `item.update`, `hygiene.grade`, `priority.reorder`, `swim_lane.create`, `swim_lane.update`, `swim_lane.log`, `memory.create`, `memory.update`, `memory.log`, `idea.create`, `idea.update`, `idea.log`, `read.create`, `read.update`, `read.log`, `pod.create`, `pod.update`, `pod.log`, `page.create`, `page.update`, `page.rollover`, `settings.update` and `batch`, plus exactly one `bootstrap.initialize` per TTHP. Read [references/EVENTS.md](references/EVENTS.md) for every payload and rule before writing.

**IDs.** Priorities `P<n>`, Top of Mind `TOM<n>`, Timeline `TL<n>` and Hygiene `HY<n>` take the next free number in their list. Treat legacy Hygiene `H<n>` IDs as `HY<n>` during replay and when resolving references; always display `HY<n>`, and continue the existing numbering. Never rewrite historical events. `next_sl = max(highest_allocated_sl, highest SL number) + 1`; MEM, IDEA, READ and POD follow the same rule, each with its own `highest_allocated_<mem|idea|read|pod>` (0 if absent). Allocate an SL, MEM, IDEA, READ or POD number only from a fresh read, and put the number you announce in the payload's `id`: if another device took it first, the event is rejected and you create it again rather than silently renumbering.

**Snapshots** are caches, not business events. Create one new `tthp-snapshot-<head>-<id>.md` in `Snapshots/` (script: `create-snapshot`) after each verified event, including one event containing a batch; this also backfills an empty or outdated folder. One per accepted batch is enough; additionally save one before rollover when needed for its reference, or on owner request. Include the rendered page and fenced JSON with full state, processed IDs, event-file manifest, head timestamp and canonical SHA-256 integrity as in EVENTS.md. Only code may compute digests; if code cannot compute them, say the event was saved but snapshot creation failed, and do not invent one. With search-only discovery, retain the incompleteness warning; never snapshot an unread or missing file. Read back the snapshot by ID and verify its JSON before reporting its filename. Nothing is overwritten.

## 6. How a page looks

Sections always appear in this order: Priorities, Top of Mind, Timeline, Hygiene, Swim Lanes, Ideas, Read, Listen/Watch, Memories, Notes. Only open items appear in Ideas (`open`, `exploring`, `parked`), Read and Listen/Watch (`queued`, `in progress`), and Memories (not superseded).

```markdown
# TTHP · cycle 3 · 2027-01-04 Mon

## Priorities (T-12 to 2027-01-16 Release review)
1. BLOCKED: P4 Finish the design review (Sam) · due 2027-01-08 Fri · SL3 · ← ToM
2. ~~P2 Book the venue~~ ✓ 2027-01-03 · ← TL

## Top of Mind
- TOM6 Budget decision still open · _(email from Alex, 2027-01-03)_

## Timeline
- 2027-01-16 Sat — TL5 Release review · T-12

## Hygiene
- HY2 Inbox triage — cadence: daily — grade: B — last: 2027-01-03

## Swim Lanes
- SL3 Data migration — active — next: dry run on staging

## Ideas
- IDEA0001 An Abstract Factory for Azure databases — open — SL3

## Read
- READ0001 ? — this paper — queued · https://example.com/paper

## Listen/Watch
- POD0001 ? — watch this podcast — queued · https://example.com/episode

## Memories
- MEM0001 How we rehearse a migration — runbook: yes

## Notes
### 2027-01-04 Mon
- DECISION: ship behind a feature flag.

_State: 48 events · next SL4 · next MEM0002 · next IDEA0002 · next READ0002 · next POD0002_
```

- The person who owns an item goes in parentheses after it. Status prefixes: `BLOCKED:`, `WAITING on <name>:`, `RISK:`, `DECISION:`.
- Dates are written `YYYY-MM-DD Ddd`; the newest Notes date comes first.
- Items archived by a rollover are hidden from the live page but stay in history.
- **Swim lane view:** goal, owner or agent, status, next action, links, linked priorities, dated log (newest first).
- **Item view** (MEM, IDEA, READ, POD): the owner's wording, status, created date, links, linked priorities and swim lanes, dated log (newest first).

## 7. Routines

### Set up (no home folder, or an empty `Events/`)
1. Say in one line what you will create.
2. Ask in one message for: the owner's name; time zone; working hours; optionally a daily refresh time, manager, key people and a handoff partner (with their time zone and channel); the highest SL, MEM, IDEA, READ and POD numbers already used in an older system (default 0, never guess); forums that need a page; first Hygiene items with cadences.
3. Establish that `Events/` is empty with a complete live listing, not an empty search or an attached ZIP. Show the bootstrap you will write. Once approved, create `Events/` and `Snapshots/` and save one `bootstrap.initialize` event (section 4; script: `init`). Never create a second bootstrap.
4. Offer to import existing pages (see Import).

### Start my day
1. Read the state.
2. **Timeline:** check today and the next 14 days in any calendar you can reach, plus dated commitments in recent mail and chats. Propose additions, propose striking passed entries, and recalculate every `T-n`.
3. **Top of Mind:** review what has arrived since the last refresh: messages from the manager and key people, mentions and unanswered direct questions, reviews waiting on the owner, work items assigned to them or recently changed, and meeting follow-ups that name them. Propose at most 5 items, each with its source.
4. **Hygiene:** flag items past their cadence or graded D, E, F or `?`. Ask for grades; never set one yourself.
5. **Swim Lanes:** show each active lane's next action, and flag lanes with no log entry for 3 or more working days.
6. **Priorities:** show the proposed order beside the current one, with a one-line reason for each move. Weigh countdowns, blocked items, commitments to the manager, stinking Hygiene and explicit decisions.
7. Present one compact proposal grouped by section. The owner replies "accept all", "accept 1,3,5" or with edits; save what is accepted as one `batch`.
8. List any source you could not reach under **Not checked**.

### During the day (apply and save at once)

The complete command vocabulary is in [references/vocabulary.json](references/vocabulary.json) and is reproduced below from that file. `TTHP help`, `TTHP ?` and "what can I say?" show the full grouped list and one example for each; `TTHP help <PREFIX>` shows that prefix's syntax, ID format and example. Help is read-only and never creates an event. Follow the prefix syntax literally: `|` separates the date or cadence from item text, and commas are ordinary text. The Python helper provides the same read-only output (`help`) and parser (`parse --text …`).

Colon captures are owner wording and are saved straight away. Keep the entire left-side item text, including commas. `TL:` requires date and text separated by `|`; `HY:` accepts an optional cadence after `|`. `READ:` and `POD:` require the URL at the end; save the owner's note and URL, not linked content, and keep the title `?` unless verified. For `MEM:`, save the owner's supplied wording; if asked to summarize a session yourself, show the proposal and save only after acceptance.

`H:` is not a capture prefix: do not create an item, and briefly reply that Hygiene uses `HY:`.

Natural-language aliases including "add priority", "new swim lane", `log SL…`, "strike" and "done" remain supported. POM is retired: `POM:`, "new POM" and `log POM…` do not create events; point the owner to `MEM:` instead.

<!-- BEGIN GENERATED VOCABULARY -->
### Top of Mind
- **TOM:** — TOM: <text>; ID: `TOM<n>`. Operation: `tom.add`. Example: `TOM: Budget needs review`. **supported**.
- **add to top of mind** — add <text> to top of mind; ID: `TOM<n>`. Example: `Add Budget needs review to top of mind`. **supported**.

### Timeline
- **TL:** — TL: <date> | <text>; ID: `TL<n>`. Operation: `timeline.add`. Example: `TL: 2027-01-16 | Release review`. **supported**.
- **add to timeline** — add <text> to timeline on <date>; ID: `TL<n>`. Example: `Add Release review to timeline on 2027-01-16`. **supported**.

### Hygiene
- **HY:** — HY: <text> | <cadence> (cadence optional); ID: `HY<n>`. Operation: `hygiene.add`. Example: `HY: Inbox triage | weekly`. **supported**.
- **add to hygiene** — add <text> to hygiene, <cadence>; ID: `HY<n>`. Example: `Add Inbox triage to hygiene, weekly`. **supported**.
- **what's stinking?** — what's stinking?; ID: `none`. Example: `What's stinking?`. **supported**.
- **grade** — grade <item or ID> <A-F or ?>; ID: `existing HY<n>`. Example: `Grade Inbox triage B`. **supported**.

### Priorities
- **P:** — P: <text>; ID: `P<n>`. Operation: `priority.add`. Example: `P: Finish the design review`. **supported**.
- **add priority** — add priority <text>; ID: `P<n>`. Example: `Add priority Finish the design review`. **supported**.
- **strike; done** — strike <ID> | done <ID>; ID: `existing item ID`. Example: `Strike P3`. **supported**.
- **move; reorder** — move <ID> to the top | reorder priorities <IDs>; ID: `existing item IDs`. Example: `Move P5 to the top`. **supported**.
- **block; waiting; at risk** — block <ID> on <person> | waiting on <person> for <ID> | <ID> is at risk; ID: `existing item ID`. Example: `Block P3 on Alex`. **supported**.

### Swim Lanes
- **SL:** — SL: <title>; ID: `SL<n>`. Operation: `swim_lane.create`. Example: `SL: Data migration`. **supported**.
- **new swim lane** — new swim lane <title>; ID: `SL<n>`. Example: `New swim lane Data migration`. **supported**.
- **log SL** — log SL<n>: <text>; ID: `existing SL<n>`. Example: `Log SL3: staging rehearsal complete`. **supported**.

### Memory
- **MEM:** — MEM: <text>; ID: `MEM0001`. Operation: `memory.create`. Example: `MEM: Save the above session as a memory`. **supported**.

### Ideas
- **IDEA:** — IDEA: <text>; ID: `IDEA0001`. Operation: `idea.create`. Example: `IDEA: We should have an Abstract Factory for Azure Databases`. **supported**.

### Read
- **READ:** — READ: <title or note> <URL>; ID: `READ0001`. Operation: `read.create`. Example: `READ: this paper https://example.com/paper`. **supported**.

### Listen/Watch
- **POD:** — POD: <title or note> <URL>; ID: `POD0001`. Operation: `pod.create`. Example: `POD: watch this podcast https://example.com/episode`. **supported**.

### Retired
- **POM:** — Retired; use MEM: <text>; ID: `none`. Example: `MEM: Save the procedure as a memory`. **retired**.
- **new POM** — Retired; use MEM: <text>; ID: `none`. Example: `MEM: Save the procedure as a memory`. **retired**.
- **log POM** — Retired; log the procedure in its MEM item; ID: `none`. Example: `Log MEM0001: procedure updated`. **retired**.

### Help
- **TTHP help; TTHP ?; what can I say?** — TTHP help [<PREFIX>]; ID: `none`. Example: `TTHP help READ`. **supported**.

### General
- **show my TTHP; check my TTHP** — show my TTHP | check my TTHP; ID: `none`. Example: `Show my TTHP`. **supported**.
- **start my day** — start my day; ID: `none`. Example: `Start my day`. **supported**.
- **close my day** — close my day; ID: `none`. Example: `Close my day`. **supported**.
- **show my week; report** — show my week | report; ID: `none`. Example: `Show my week`. **supported**.

### Collections
- **log MEM; log IDEA; log READ; log POD** — log <MEM|IDEA|READ|POD><nnnn>: <text>; ID: `existing collection ID`. Example: `Log IDEA0001: compare database options`. **supported**.
- **update collection status** — <IDEA|READ|POD><nnnn> is <valid status>; ID: `existing collection ID`. Example: `IDEA0001 is exploring`. **supported**.

### Notes
- **note; decided** — note: <text> | decided: <text>; ID: `none`. Example: `Decided: ship behind a feature flag`. **supported**.

### Cycles
- **roll over** — roll over [<page>]; ID: `none`. Example: `Roll over TTHP`. **supported**.

### Forums
- **prep my forum** — prep my <forum>; ID: `none`. Example: `Prep my weekly sync`. **supported**.

### Setup
- **set up; import** — set up TTHP | import <source>; ID: `none`. Example: `Set up TTHP`. **supported**.
<!-- END GENERATED VOCABULARY -->

The vocabulary is generated with `render_vocabulary_section()` from `references/vocabulary.json`; the test suite checks that this block and the parser's handled prefixes exactly match the vocabulary source.

### Close my day
1. Show what was struck and added today, and the Priorities nobody touched.
2. Ask one question: "Anything to carry, drop or note?"
3. If a handoff partner is set, draft a handoff of 6 lines or fewer: what moved, what is blocked, and what they could pick up in their working hours. Send it only after the owner confirms.

### Prep my <forum>
Read `TTHP <forum>`, bring in master-page items that involve that forum's people or topics, and produce: the status of the owner's commitments to them (done, in progress, at risk), the asks and decisions needed, and three talking points. Anything you draft is sent only after the owner confirms.

### What's stinking?
List overdue and low-grade Hygiene items across all pages.

### Show my week / report
A read-only roll-up of all pages: Priorities, the next 7 days of Timeline, active swim lanes and stinking Hygiene.

### Roll over <page>
Suggest a rollover when more than half the Priorities are struck, a Timeline milestone has passed, or 30 days have gone by since the last one. The owner can ask at any time.
1. Show a cycle summary: completed items, slipped Timeline entries, the Hygiene trend, and swim lanes started or finished.
2. Once the owner confirms, save a snapshot, then a `page.rollover` event that references it. Struck items are archived (never deleted) and the cycle number goes up.
3. Optionally save a read-only copy of the closed cycle in `Views/` as `<page> YYYY-MM-DD cycle <n>.md`.

### Import
Read the owner's existing pages or lists from any notes app or document. Map them to the sections above, keeping links and strike-throughs; convert dates to `YYYY-MM-DD` (`?` when the year is unclear); show the mapping, and save it as one `batch` only after the owner approves.

### Check my TTHP
Read again using section 3 and report events, snapshots, warnings, rejected events and counters. Include the search incompleteness warning or ZIP scope when applicable. Never repair anything by editing or deleting files: propose a new event instead.

### What is TTHP?
Explain section 1 in plain words, then the current page's cadence, countdown and cycle.

## 8. Settings

Settings live in the state; change them with `settings.update`.

```yaml
home: Documents/TTHP
excluded_paths: [Documents/documents/Copilot/Created]
time_zone: <IANA name, e.g. America/Chicago>   # used for every date and T-n
working_hours: <e.g. 08:00-17:00>
daily_refresh: <e.g. 07:30, or null>
top_of_mind_limit: 7
manager: <name or null>
key_people: []                    # whose messages count as Top of Mind signals
handoff_partner: <name or null>   # receives the end-of-day handoff
handoff_partner_time_zone: <IANA name or null>
handoff_channel: <chat, channel or email, or null>
```

Write every date and countdown in `time_zone`. When a handoff partner or meeting is in another zone and the hour matters, show both (`16:00 local / 08:00 partner`).

## 9. Guardrails

1. An item leaves the live page only through a confirmed rollover, and never leaves history.
2. Anything that goes outside TTHP (email, chat posts, tasks in other apps, meeting changes) needs the owner's confirmation first.
3. Inferred items are proposals and carry their source or the label *proposed*.
4. Record facts, commitments and decisions about other people, never judgements of their performance, ability or character.
5. Keep the owner's own wording.
6. TTHP data stays in the home folder: never copy it into links, external services or other people's spaces.

## 10. Files in this skill

| File | When to use it |
|---|---|
| [references/EVENTS.md](references/EVENTS.md) | Before any write, rollover, recovery or manual replay: schemas, every operation, replay and conflict rules. |
| [references/vocabulary.json](references/vocabulary.json) | Machine-readable source of truth for capture prefixes, conversational commands, examples and retired phrases. |
| `scripts/tthp_store.py` | Offline helper (Python 3, standard library only): `help`, `parse`, `init`, `replay`, `create-event`, `create-snapshot`, `render`. It never touches cloud storage; you upload what it prepares. |
| `scripts/test_tthp_store.py` | Self-test for the helper: `python3 scripts/test_tthp_store.py`. |

If you cannot run scripts, everything above still works by hand: the files are plain JSON.
