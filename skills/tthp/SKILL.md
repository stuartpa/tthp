---
name: tthp
description: TTHP (Top of Mind, Timeline, Hygiene into Priorities) is a lightweight personal operating system for running a job. Capture what is on your mind, dated commitments and recurring upkeep, turn them into one owner-ordered priority list, and track numbered swim lanes and POM timeboxes. Use for 'TTHP', 'show my TTHP', 'start my day', 'close my day', 'TOM', top of mind, timeline, hygiene, priorities, strike or done, new swim lane, new POM, forum or 1:1 prep, what's stinking, weekly report, rollover, or setting up, importing or checking TTHP data. Every change is saved as a new append-only file in a folder the user owns, and nothing is overwritten.
---

# TTHP

**Top of Mind, Timeline, Hygiene → Priorities** · event schema 1

Plugin version: 2.0.0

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
- **POMs (`POM1`, `POM2` …):** numbered, timeboxed records of non-routine work (25 minutes by default) with a log, an outcome and evidence links. A POM that captures a repeatable procedure is marked as a runbook and linked each time it is reused.
- **Forums:** extra pages named `TTHP <forum>` for a recurring meeting or relationship, each with its own sections, cadence and cycle.
- **Cycles:** a page runs in cycles. A rollover closes a cycle: struck items leave the live page but stay in history.

SL and POM numbers are global: they only go up and are never reused.

**Invariants (never break these):**
1. **Strike, never delete.** Done or abandoned items show as `~~item~~ ✓ YYYY-MM-DD` until the next rollover and stay in history for good.
2. **Append, never overwrite.** Every change is a new file. Never edit, rename, move or delete a file in the TTHP home folder.
3. **The owner decides.** Anything you infer is a proposal until the owner accepts it; anything the owner states directly is applied at once.
4. **Never invent.** Dates, owners, sources, grades, completion and numbers come from the owner or a cited source; otherwise write `?`.
5. **Links, not copies.** Link to documents, tickets, pull requests, recordings and dashboards rather than copying their content.
6. **Saved means verified.** Say "Saved" only after reading the new file back (section 4).

## 2. Where TTHP lives

All TTHP data lives in the owner's **home folder**, in storage the owner controls and you can list, read and create files in, such as OneDrive, Google Drive, Dropbox or a local folder.

Find the home folder in this order:
1. A location the owner gives in this conversation, or has saved in your memory or custom instructions (for example "My TTHP folder is Documents/TTHP").
2. A folder named `TTHP` at the top level of the owner's personal storage.
3. Otherwise ask once: "Where is your TTHP folder? Give me its path, or say **set up** to create one." Once answered, suggest the owner saves it to your memory so you don't need to ask again.

If your file tools can only create files in one fixed folder, use that folder (or a `TTHP` folder inside it) as the home and tell the owner where it is.

Find TTHP data by **listing folders, never by searching**: search indexes lag, and an event file you never see silently corrupts the state.

```text
<home>/
  Events/      one JSON file per change    append-only, the source of truth
  Snapshots/   full-state checkpoints      append-only, a cache
  Views/       readable Markdown copies    optional, create-only
```

Anything else in the home folder (older notes, Markdown pages) is not state. Leave it untouched; if it disagrees with the replayed state, say so rather than "fixing" either.

## 3. Reading the state

Do this at the start of every TTHP conversation and again just before every write.
1. List `Events/` completely, including every page of results and every subfolder, then list `Snapshots/`.
2. **If you can run Python** and copy the files to a working folder, run `python3 scripts/tthp_store.py replay --root <copy>`. It checks integrity, replays every event and prints a summary with warnings; `render` prints a page view.
3. **Otherwise**, start from the newest snapshot (by `created_at`) and apply every event not in its `included_event_ids`, in `(timestamp, event_id)` order, using the rules in [references/EVENTS.md](references/EVENTS.md). With no snapshot, start from the `bootstrap.initialize` event.
4. **Stop and tell the owner, without writing anything,** if `Events/` cannot be listed, or it holds events but no `bootstrap.initialize`.
5. **Warn, then carry on,** when a file is unreadable or fails its integrity check (it is skipped), an event cannot be applied (it is rejected; say why), two different files share one `event_id` (neither is applied), or a snapshot disagrees with the events (it is ignored; events win). If a snapshot lists an event that is not in `Events/`, list the folder again; if it is still missing, warn that the listing may be incomplete.
6. Never rebuild the state from conversation memory or from Markdown pages.

## 4. Saving a change

Every accepted change becomes one new event file in `Events/`.
1. Read the state (section 3) so you write against the latest history.
2. Build the event (section 5): one operation, or one `batch` when the owner accepts several changes together.
3. **If you can run Python**, prepare the file with `python3 scripts/tthp_store.py create-event --root <copy> --operation <op> --payload <payload.json> --output <copy>/Events`. It sets the ID and timestamp, pins any new SL or POM number, adds a SHA-256 integrity block and refuses a change that would be rejected. **Otherwise** write the JSON yourself and leave out `integrity`; never make up a digest.
4. Create the file in `Events/` under a new name, `tthp-event-<YYYYMMDDTHHMMSSZ>-<event_id>.json`. If your tool reports that the name exists or renames the file, stop: never overwrite.
5. Verify: list `Events/` again, read the new file back and check that the change appears exactly once in the replayed state. Then reply "✅ Saved", with any new IDs.
6. If any step fails, reply "⚠️ Not saved" and show the event JSON in a code block so the owner can save it by hand. If a write was interrupted, look for its `event_id` before trying again, so nothing is saved twice.

Owner statements ("TOM: …", "strike P3") are saved straight away. Your own inferences are saved only after the owner accepts them.

## 5. Events, IDs and snapshots

```json
{
  "schema_version": 1,
  "event_id": "0b6c2a1e-5d1f-4c55-9a51-3d2f6c9e7a10",
  "timestamp": "2027-01-04T07:30:00Z",
  "operation": "tom.add",
  "target": "tthp",
  "payload": {"text": "Budget decision still open", "source": "email from Alex"}
}
```

- `event_id` is a new random UUID. `timestamp` is UTC and later than the newest existing event; if your clock says otherwise, use the newest timestamp plus one second. `target` is always `tthp`.
- Optional fields: `precondition` (`{"head_event_id": "<newest event you read>"}`) and `integrity` (only ever written by the script).
- Operations: `tom.add`, `priority.add`, `timeline.add`, `hygiene.add`, `note.add`, `item.strike`, `item.status`, `item.update`, `hygiene.grade`, `priority.reorder`, `swim_lane.create`, `swim_lane.update`, `swim_lane.log`, `pom.create`, `pom.update`, `pom.log`, `page.create`, `page.update`, `page.rollover`, `settings.update` and `batch`, plus exactly one `bootstrap.initialize` per TTHP. Read [references/EVENTS.md](references/EVENTS.md) for every payload and rule before writing.

**IDs.** Priorities `P<n>`, Top of Mind `TOM<n>`, Timeline `TL<n>` and Hygiene `H<n>` take the next free number in their list. `next_sl = max(highest_allocated_sl, highest SL number) + 1` and `next_pom = max(historical_max_pom, highest POM number) + 1`. Allocate an SL or POM only from a fresh read, and put the number you announce in the payload's `id`: if another device took it first, the event is rejected and you create it again rather than silently renumbering.

**Snapshots** are caches, not business events. Create one as a new file in `Snapshots/` (script: `create-snapshot`) before every rollover, whenever 20 or more events have been added since the last one, or when the owner asks.

## 6. How a page looks

Sections always appear in this order: Priorities, Top of Mind, Timeline, Hygiene, Swim Lanes, Notes.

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
- H2 Inbox triage — cadence: daily — grade: B — last: 2027-01-03

## Swim Lanes
- SL3 Data migration — active — next: dry run on staging

## Notes
### 2027-01-04 Mon
- DECISION: ship behind a feature flag.

_State: 48 events · next SL4 · next POM18_
```

- The person who owns an item goes in parentheses after it. Status prefixes: `BLOCKED:`, `WAITING on <name>:`, `RISK:`, `DECISION:`.
- Dates are written `YYYY-MM-DD Ddd`; the newest Notes date comes first.
- Items archived by a rollover are hidden from the live page but stay in history.
- **Swim lane view:** goal, owner or agent, status, next action, links, linked priorities and POMs, dated log (newest first).
- **POM view:** `POM<n> <title>`, started, linked priority or swim lane, timebox, log, outcome, evidence links, runbook yes or no.

## 7. Routines

### Set up (no home folder, or an empty `Events/`)
1. Say in one line what you will create.
2. Ask in one message for: the owner's name; time zone; working hours; optionally a daily refresh time, manager, key people and a handoff partner (with their time zone and channel); the highest swim lane and POM numbers already used in an older system (default 0, never guess); forums that need a page; first Hygiene items with cadences.
3. Show the bootstrap you will write. Once approved, create `Events/` and `Snapshots/` and save one `bootstrap.initialize` event (section 4; script: `init`). Never create a second bootstrap.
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

| The owner says | Operation |
|---|---|
| "TOM: X" or "add X to top of mind" | `tom.add` |
| "add X to the timeline on <date>" / "add X to hygiene, weekly" | `timeline.add` / `hygiene.add` |
| "add priority X" | `priority.add` (added last, `← Decision`) |
| "strike X" or "done X" | `item.strike` (if more than one item matches, ask which) |
| "grade <hygiene item> B" | `hygiene.grade` (`last_checked` is today) |
| "block X on Y" / "waiting on Z for X" / "X is at risk" | `item.status` (`blocked`, `waiting` with `waiting_on`, `risk`) |
| "note: …" / "decided: …" | `note.add` (prefix decisions with `DECISION:`) |
| "move P5 to the top" or a new order | `priority.reorder` |
| "new swim lane X" / "new POM X" | `swim_lane.create` / `pom.create` |
| "log SL3: …" / "log POM18: …" | `swim_lane.log` / `pom.log` |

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
List everything again, replay from the bootstrap and report events, snapshots, warnings, rejected events and counters. Never repair anything by editing or deleting files: propose a new event instead.

### What is TTHP?
Explain section 1 in plain words, then the current page's cadence, countdown and cycle.

## 8. Settings

Settings live in the state; change them with `settings.update`.

```yaml
time_zone: <IANA name, e.g. America/Chicago>   # used for every date and T-n
working_hours: <e.g. 08:00-17:00>
daily_refresh: <e.g. 07:30, or null>
pom_timebox_minutes: 25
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
| `scripts/tthp_store.py` | Offline helper (Python 3, standard library only): `init`, `replay`, `create-event`, `create-snapshot`, `render`. It never touches cloud storage; you upload what it prepares. |
| `scripts/test_tthp_store.py` | Self-test for the helper: `python3 scripts/test_tthp_store.py`. |

If you cannot run scripts, everything above still works by hand: the files are plain JSON.
