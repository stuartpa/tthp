# SEED001: TTHP

- **Created:** 2026-07-10
- **Authors:** Stuart (practice, history, and product choices); GitHub Copilot (gathering)
- **Origin:** New build
- **Status:** GATHERING
- **Intended publication:** Public repository `stuartpa/tthp`, MIT licensed

> A SEED is raw material, not a specification. It preserves the source narrative,
> confirmed choices, observations, constraints, candidate reasoning, and unanswered
> questions from which `/speckit.specify` can later distil a specification. No
> application stack or final API is selected here.

## Evidence labels used in this SEED

- **CONFIRMED FACT** — supplied by Stuart as history or current-practice fact.
- **CONFIRMED CHOICE** — an explicit product or domain decision supplied by Stuart.
- **REPOSITORY OBSERVATION** — directly observed in the local repositories.
- **SCREENSHOT OBSERVATION** — visible in screenshots supplied in the conversation;
  the screenshots are not yet durable repository artifacts.
- **INFERENCE** — candidate interpretation or design material to test later; not a
  settled requirement or API.
- **OPEN** — unresolved and requiring research or an explicit choice.

Facts and confirmed choices below are intentionally kept separate from inferences.
Historical recollections are recorded as Stuart's recollections rather than presented
as independently verified corporate history.

## The ask

Create a product from TTHP, Stuart's long-running personal and
engineering-management practice, without prematurely choosing an application stack.
The product should make a TTHP available through conversational channels while
preserving its history, rich content, completion semantics, and unusually strong
rollover safety rules.

The first product proof is to use Microsoft OneNote as the authoritative content
provider and Microsoft Teams as the conversational channel. The domain must remain
independent of those products so that other providers and channels can be added
through explicit adapters and capability contracts rather than through name- or
shape-based guesses.

This SEED must be sufficient source memory for a later Stage 1 `/speckit.specify` run.
It does not create application code, settle the technology stack, define the workshop,
or claim that the product is ready.

## What TTHP is

### Confirmed product and history facts

1. **CONFIRMED FACT — long-lived practice.** TTHP is a management system invented and
   used by Stuart for more than ten years. Dozens, and possibly hundreds, of people
   have used it.
2. **CONFIRMED FACT — engineering lineage.** It incorporates engineering-management
   practices that emerged from the Microsoft SQL Server team in the mid-2000s, when
   Stuart worked on Yukon and WinFS.
3. **CONFIRMED FACT — remembered moment of invention.** Stuart remembers the idea
   arriving as a thunderbolt while he was standing in Microsoft's Aliso Viejo
   development office. He was then Group Program Manager for the Data Warehousing
   team working to release Azure SQL Data Warehouse. That product later became
   Synapse and is now part of Microsoft Fabric.
4. **CONFIRMED FACT — cultural purpose.** Publishing TTHP is intended both as giving
   back to the community and as preserving culture from the SQL Server engineering
   team at the height of its powers. Stuart associates that culture in particular
   with engineering leaders David Campbell and Peter Spiro.
5. **CONFIRMED FACT — current implementation.** The established practice lives in
   Microsoft OneNote, with historical pages going back more than ten years. More
   examples are expected to be gathered through the ongoing conversation and later
   research.
6. **CONFIRMED CHOICE — publication.** The intended product repository is public
  [`stuartpa/tthp`](https://github.com/stuartpa/tthp) under the MIT License. The
  public GitHub repository exists, the local `origin` targets it, and the local
  `LICENSE` contains the MIT License. The initial `main` branch was pushed, is the
  GitHub default branch, and tracks `origin/main`.
7. **CONFIRMED CHOICE — engineering method.** The product will be built with
   EngLoopKit and SpecExplorerKit (SEK). This records a method, not readiness:
   readiness can be established only by later model, exploration, conformance,
   coverage, architecture, and green-test gates.

### Confirmed name and organizing idea

**TTHP** means:

- **Top of Mind** — matters that currently need attention.
- **Timeline** — commitments, events, and time-oriented context.
- **Hygiene** — work that may not be urgent now but causes things to “stink” when
  neglected for too long.
- **Priorities** — what should be done today after considering the other three views.

It is also written **TTH→P**:

> Top of Mind + Timeline + Hygiene together lead to Priorities for the day.

This arrow is important domain meaning, not merely a visual abbreviation. Priorities
are informed by the other three perspectives rather than treated as an unrelated
fourth list.

## Why / for whom

### Confirmed purpose

- Preserve and share a practice that has already survived more than a decade of real
  use rather than inventing a new task-list metaphor from scratch.
- Give Stuart a durable, conversational way to continue using TTHP while retaining
  the authoritative OneNote history and familiar semantics.
- Make the practice available to the wider community as a contribution and as a
  record of SQL Server engineering-management culture.
- Support an owner first, with content private to that owner by default and available
  to others only through explicit sharing.
- Supply a real product domain that can later be modelled and explored with SEK.

### Candidate audiences — inference, not yet validated

- **INFERENCE:** individuals managing engineering or other complex work who need to
  balance immediate attention, time commitments, neglected maintenance, and daily
  priorities.
- **INFERENCE:** managers or collaborators explicitly invited by the owner to view or
  participate in a TTHP.
- **INFERENCE:** provider and channel adapter authors who need stable domain contracts
  without inheriting OneNote or Teams semantics.

The workshop audience is related but not a TTHP product audience by default; workshop
scope is recorded separately below.

## Current-practice and screenshot observations

The following are observations, not a complete schema for ten years of OneNote use:

1. **SCREENSHOT OBSERVATION — live plus archive shape.** One screenshot shows a
   OneNote section with many dated pages spanning approximately 2015–2025 and a
   distinct stable live page titled `TTHP Stuart`. This supports, but does not by
   itself prove, the live-page-plus-dated-archives model. The exact model is confirmed
   separately by Stuart's rollover choice below.
2. **SCREENSHOT OBSERVATION — four visible sections.** A dated example page titled
   `02/21/2022` visibly contains the sections Priorities, Top of Mind, Timeline, and
   Hygiene.
3. **SCREENSHOT OBSERVATION — rich structure.** Content includes headings, numbered
   lists, bulleted lists, nested bullets, hyperlinks, dates or month groupings, and
   strikethrough on completed items.
4. **SCREENSHOT OBSERVATION — incomplete inventory.** The screenshots cannot establish
   every OneNote construct used during the prior decade. They do not settle support
   for tags, attachments, embedded files, images, tables, ink, checkboxes, or other
   constructs.
5. **REPOSITORY OBSERVATION — samples are not durable yet.** The screenshots are
   conversational source material, not files committed to this repository. Consented
   and redacted historical samples or exports are needed before they can become
   fixtures, examples, or research evidence.

Private names, events, and task content visible in historical material should not be
copied into product documentation or fixtures unless specifically consented and
redacted. This SEED records only the structural observations needed for discovery.

## Glossary and explicit domain semantics

| Term | Evidence | Meaning in this gathering document |
|---|---|---|
| TTHP | CONFIRMED FACT | The combined management practice comprising Top of Mind, Timeline, Hygiene, and Priorities. |
| TTH→P | CONFIRMED FACT | The relationship in which Top of Mind, Timeline, and Hygiene inform the day's Priorities. |
| Top of Mind | CONFIRMED FACT | Matters currently demanding attention. Exact item schema remains open. |
| Timeline | CONFIRMED FACT | Time-oriented commitments, events, dates, or context. Exact scheduling semantics remain open. |
| Hygiene | CONFIRMED FACT | Non-urgent work that creates accumulating trouble or “stink” if neglected. |
| Priorities | CONFIRMED FACT | The day's selected focus after considering Top of Mind, Timeline, and Hygiene. |
| Item | INFERENCE | A convenient neutral term for a unit of content. It must not imply that every rich-content block is a simple task or checkbox. |
| Completion | CONFIRMED CHOICE | Represented by strikethrough. Completion does not delete content. |
| Normal use | CONFIRMED CHOICE | Day-to-day capture, editing, organization, and completion outside the exceptional rollover cleanup transaction. |
| Live page / live logical identity | CONFIRMED CHOICE | The one stable TTHP that remains at the head and continues to be the owner's current working page across rollovers. A provider-neutral identity is required; its concrete OneNote identity is open. |
| Archive | CONFIRMED CHOICE | A complete, dated, durably created and verified snapshot of the live page at rollover time, including struck-through content. It is immutable and is never cleaned. |
| Rollover | CONFIRMED CHOICE | The exceptional snapshot-before-cleanup operation used after a TTHP has changed significantly. Initially it occurs only through explicit user intent. |
| Significant change | CONFIRMED CHOICE / OPEN DETAIL | The human judgment that a rollover is warranted. The product must not initially guess it from names or content; objective guidance, if any, remains open. |
| Cleanup | CONFIRMED CHOICE | Removal of struck-through items from the live page only after its complete archive has been durably created and verified. This is the one confirmed removal path and must not erase retained history. |
| Authoritative content provider | CONFIRMED CHOICE | The configured provider that owns the TTHP content and truth. OneNote is the initial authoritative provider. The service must not silently maintain or switch to another source of truth. |
| Content-provider adapter | CONFIRMED CHOICE | A replaceable boundary implementation that maps explicit provider capabilities to generic TTHP domain operations. |
| Channel adapter | CONFIRMED CHOICE | A replaceable conversational boundary. Teams is first; WhatsApp and Telegram are later candidates. |
| Explicit sharing | CONFIRMED CHOICE / OPEN DETAIL | Access granted deliberately by the owner rather than public or ambient access. Roles and permissions remain open. |
| Rich-content fidelity | CONFIRMED CONSTRAINT | Preservation of the meaningful content and structure needed to avoid damage during reads, edits, and especially rollover. The complete construct inventory is open. |

### Confirmed domain invariants

1. Nothing is deleted during normal use.
2. Completion is represented by applying strikethrough.
3. A rollover occurs when the TTHP has changed significantly.
4. Initially, the decision to roll over is explicit user intent. It is not inferred
   from page names, content patterns, elapsed time, item counts, or any other guessed
   heuristic.
5. Exactly one stable live page or logical identity remains at the head across
   rollovers.
6. Rollover first copies the complete live page, including struck-through items, to a
   dated immutable archive.
7. Struck-through items may be removed from the live page only after the snapshot is
   durably created and verified.
8. The archive is never cleaned or subsequently edited.
9. A failed or ambiguous archive operation must fail closed: the live page is not
   cleaned unless archive verification succeeds.
10. Rollover must be idempotent or recoverable, detect concurrency, and never leave a
    partial outcome that loses completed history.
11. The configured content provider is authoritative. Failure or unavailability must
    not cause a silent switch to another provider, a shadow source of truth, stale
    content, or guessed data.
12. Content is private to the owner by default and shared only explicitly.

### Important reconciliation of “nothing is deleted” and rollover cleanup

The two rules are compatible only if rollover cleanup remains an exceptional,
verified operation. A completed item disappears from the live working page only after
that same item—and the complete surrounding page state—exists in an immutable,
verified archive. Removal from the live view is not permission to erase retained
history. Any behavior that cleans the live page before verification, cleans the
archive, or offers ordinary deletion would violate the confirmed semantics.

## Rollover state and transaction narrative

### Confirmed transaction ordering

A rollover has one safety-critical ordering:

1. **Explicit request.** The user explicitly asks to roll over the stable live TTHP.
2. **Complete source capture.** The complete current live page is captured, including
   struck-through and non-struck-through content and all rich content needed for a
   faithful archive.
3. **Dated archive creation.** A dated archive is created in the authoritative content
   provider. Date, timezone, and collision naming are unresolved.
4. **Durability verification.** The archive is verified as durably created and as the
   complete snapshot intended by this operation.
5. **Fail-closed gate.** If creation or verification fails, is unsupported, or is
   ambiguous, cleanup does not begin and the live page remains unchanged.
6. **Concurrency gate.** The operation must detect whether the live source changed in
   a way that makes cleanup unsafe between capture and mutation. An unsafe or
   ambiguous change stops cleanup rather than guessing.
7. **Live cleanup.** Only after the verified snapshot and concurrency gates pass are
   struck-through items from the snapshotted live state removed from the stable live
   page.
8. **Archive immutability.** The archive is not cleaned, rewritten, or subsequently
   edited.
9. **Recoverable completion.** A retry or reconciliation after an interrupted
   operation must preserve the verified archive, avoid duplicate destructive work,
   and converge without losing completed history.

The archive creation and live cleanup may not be supported by a single physical
transaction in every provider. The required domain outcome nevertheless behaves as a
recoverable transaction: a safe intermediate state may contain a verified archive and
an as-yet-uncleaned live page, but never a cleaned live page without the verified
archive.

### Illustrative transaction mechanics — inference, not a settled API

The following is candidate reasoning for later specification and modelling:

1. **INFERENCE — operation identity.** Assign each explicit rollover request a stable
   operation identifier. Retrying that identifier should refer to the same intended
   archive and source revision.
2. **INFERENCE — optimistic concurrency.** Read the live content together with an
   authoritative revision or concurrency token. Refuse to infer safety if the
   provider cannot expose an adequate concurrency mechanism.
3. **INFERENCE — idempotent archive creation.** Create or locate the archive using the
   operation identity. If an archive already exists for that operation, verify that
   it represents the same source revision rather than creating another silently.
4. **INFERENCE — read-back verification.** Verify the archive through an authoritative
   provider operation. The exact evidence might be a provider-native immutable-copy
   result, a read-back comparison, a stable content digest, or another explicit
   capability. The product must not pretend a shallow acknowledgement proves rich
   content fidelity.
5. **INFERENCE — revision recheck.** Before cleanup, confirm that the live revision is
   still the captured revision or apply an explicitly safe conditional mutation.
6. **INFERENCE — scoped cleanup.** Remove only completion-marked content represented
   in the verified snapshot. A concurrent addition or edit must not be removed merely
   because it resembles older content.
7. **INFERENCE — postcondition verification.** Verify the live update and record the
   archive identity, source revision, resulting live revision, actor, operation
   identity, and outcome as audit evidence.
8. **INFERENCE — reconciliation.** If the provider response is lost after a mutation,
   inspect authoritative state using the same operation identity and revisions. Do
   not replay cleanup blindly and do not switch providers.

### Candidate rollover states — inference for later SEK work

These names are illustrative and deliberately provider-neutral:

| Candidate state | Meaning | Permitted next direction |
|---|---|---|
| `Idle` | No rollover is in progress. | Accept an explicit request. |
| `SourceCaptured` | Complete live content and its authoritative revision are captured; live content is unchanged. | Create the archive or abort safely. |
| `ArchiveUnverified` | Archive creation may have occurred, but durability or equivalence is not yet proven. | Verify or reconcile; never clean live content. |
| `ArchiveVerified` | A complete durable archive is proven for the captured source. | Recheck concurrency, then conditionally clean; a safe pause is allowed. |
| `CleanupUncertain` | A cleanup request may have reached the provider but its outcome is unknown. | Reconcile from authoritative state; never repeat blindly. |
| `Completed` | Verified archive exists and the stable live page has had only the eligible struck-through content removed. | Return the operation result idempotently. |
| `FailedClosed` | A required capability, verification, authorization, or concurrency condition failed. | Preserve history and surface an actionable error; retry only with authoritative evidence. |

A separate “rollback by deleting the archive” state is intentionally absent because
archive deletion or rewriting conflicts with the confirmed immutability rule.

### Failure consequences

| Failure point | Required safe consequence |
|---|---|
| Before archive creation | Live page remains unchanged; the failure is visible. |
| Archive may exist but cannot be verified | Live page remains unchanged; reconcile or fail clearly. Do not assume success. |
| Archive verified, cleanup not started | Safe recoverable intermediate state: archive remains and live page still contains completed history. |
| Concurrent live edit detected before cleanup | Do not clean. Preserve the archive already created, report the conflict, and require explicit recovery or a new rollover decision. |
| Cleanup request outcome is ambiguous | Read and reconcile authoritative state; do not replay blindly or use a fallback provider. |
| Cleanup fails after verified archive | Keep the immutable archive and report an incomplete rollover. Retry must be idempotent or scoped to the same operation. |
| Audit recording fails | Whether completion may be reported is unresolved; no audit failure may justify deleting or rewriting the archive or guessing the live state. |

## Candidate invariants for eventual SEK modelling

The first group restates confirmed behavior. The second group is inferred test/model
material that should be reviewed before becoming a model contract.

### Directly grounded in confirmed choices

1. **Snapshot before cleanup:** no transition removes completion-marked live content
   unless the matching complete archive is already durable and verified.
2. **Complete archive:** each rollover archive contains the entire captured live page,
   including struck-through and active content.
3. **Archive immutability:** once created for rollover, archive content never changes.
4. **No completed-history loss:** every completion-marked unit removed from the live
   page remains represented in a verified archive.
5. **Stable live identity:** rollover does not replace the one live logical TTHP with
   a new current identity.
6. **No normal deletion:** ordinary domain actions cannot erase content.
7. **Explicit rollover intent:** no rollover starts solely because of content, names,
   dates, counts, or elapsed time.
8. **Authoritative provider only:** domain state is neither committed from nor silently
   recovered through an unconfigured alternate source of truth.
9. **Private by default:** an actor without explicit owner-granted access cannot read
   or mutate the TTHP.
10. **Fail closed:** missing capability, failed verification, ambiguous state, or
    concurrency conflict cannot be converted into apparent success.

### Candidate derived invariants — inference

1. **Idempotent command:** repeating the same rollover operation identifier produces
   at most one logical archive and does not remove additional live content.
2. **Revision correspondence:** a verified archive records or proves which live
   revision it represents.
3. **Conditional cleanup:** cleanup succeeds only against the source revision that was
   captured or under an explicitly modelled merge rule; no merge rule is confirmed
   yet.
4. **Monotonic archive history:** successful rollovers add archives and never remove or
   mutate earlier archives.
5. **Safe interruption:** every reachable interruption state either has an unchanged
   live page or has a verified archive that contains all content removed from live.
6. **Capability gate:** rollover is unavailable, with an actionable error, when the
   provider cannot explicitly support complete capture, durable archive creation,
   verification, immutability, and safe concurrency.
7. **No shape inference:** domain transitions do not depend on provider page names,
   OneNote section layout, Teams message form, item positions, or known text patterns.
8. **Audit correlation:** all effects of a rollover can be correlated to one actor,
   explicit request, source revision, archive identity, and operation identity.
9. **Semantic completion exposure:** conversational projections expose completion as a
   semantic state as well as visual strikethrough so assistive technology is not
   forced to infer styling.

### Illustrative model vocabulary — inference

Potential model state could include:

- stable live logical identifier;
- live authoritative revision and abstract rich-content value;
- completion marks within that content;
- immutable archive set and each archive's source revision;
- configured provider identity and declared capabilities;
- owner and explicitly shared principals;
- pending rollover operation identifier and phase;
- archive-verification evidence;
- concurrent-mutation flag or revision mismatch;
- last observable success or actionable failure.

Potential actions could include `CaptureContent`, `EditLive`, `MarkComplete`,
`RequestRollover`, `CreateArchive`, `VerifyArchive`, `CleanLiveConditionally`,
`Interrupt`, `Retry`, `ConcurrentEdit`, `ShareExplicitly`, and `RevokeSharing`.
These are modelling prompts, not settled user commands or code APIs.

## Product direction and initial MVP

### Confirmed MVP frame

- **CONFIRMED CHOICE — provider:** Microsoft OneNote is the first content-provider
  adapter and the initial authoritative provider.
- **CONFIRMED CHOICE — channel:** Microsoft Teams is the first conversational-channel
  adapter.
- **CONFIRMED CHOICE — later channels:** WhatsApp and Telegram are later adapters, not
  MVP channels.
- **CONFIRMED CHOICE — authority:** the configured content provider is authoritative.
  The service must not silently keep, promote, or switch to a separate content source
  of truth.
- **CONFIRMED CHOICE — privacy:** a TTHP is private to its owner by default and shared
  only through explicit action.
- **CONFIRMED CHOICE — boundaries:** generic domain behavior must not depend on
  OneNote or Teams names, object shapes, page conventions, message formats, or other
  application-specific heuristics.
- **CONFIRMED CHOICE — capabilities:** provider capabilities are explicit. A missing
  required capability produces a clear failure instead of a guessed fallback.

### Candidate MVP capability envelope — inference for specification

The following capabilities are implied by the product direction but have not yet been
confirmed at interaction-detail level:

1. Explicitly configure the owner's authoritative provider target rather than search
   for a page by title or inferred section shape.
2. Authenticate the owner and access only the explicitly configured TTHP scope.
3. Retrieve and present the live TTHP through Teams without changing authority.
4. Capture or edit content in the four TTHP perspectives while retaining meaningful
   rich structure.
5. Mark content complete by applying strikethrough rather than deleting it.
6. Accept an explicit rollover request and execute the verified snapshot-before-
   cleanup transaction.
7. Let authorized users inspect dated archives without mutating them.
8. Surface provider capability, authorization, concurrency, fidelity, and verification
   failures clearly.
9. Apply explicit owner-controlled sharing and revocation once roles are defined.
10. Produce privacy-conscious audit evidence for mutations and rollovers.

Whether all ten belong in the first shippable slice, and the exact ordering of slices,
must be decided during specification. The rollover safety invariants are not optional
wherever rollover is exposed.

### Explicit non-goals for the initial product slice

- Selecting or prescribing an application language, framework, database, hosting
  model, bot framework, deployment platform, or concrete API shape in this SEED.
- Implementing WhatsApp or Telegram adapters in the MVP.
- Building the EngLoopKit workshop inside the TTHP product repository.
- Automatically deciding that change is “significant” or silently initiating
  rollover.
- Maintaining a hidden shadow TTHP or changing authority when OneNote is unavailable.
- Flattening rich content during rollover when fidelity cannot be proven.
- Editing, cleaning, or deleting rollover archives.
- Making owner content public by default.
- Publishing private historical pages as examples or fixtures without explicit
  consent and redaction.
- Claiming product readiness merely because an MVP, pilot, model, or exploration
  exists. The later EngLoopKit readiness gate remains required.

Bulk history migration is not declared either an MVP goal or a non-goal yet. Existing
OneNote history, in-place operation, research imports, and future provider migration
need clarification.

## Provider and channel boundary considerations

### Confirmed boundary rules

1. Domain semantics—completion, no normal deletion, explicit rollover, immutable
   archives, stable live identity, privacy defaults, and authority—belong outside the
   OneNote and Teams adapters.
2. The OneNote adapter maps explicit OneNote capabilities and identities into generic
   provider contracts. It must not teach the domain to recognize titles such as
   `TTHP Stuart` or dated-page naming patterns.
3. The Teams adapter maps authenticated conversational interaction into generic domain
   intents and renders domain results. It must not become the source of truth.
4. A replacement provider or channel should not require changes to rollover rules or
   TTHP meaning.
5. Unsupported capability is an error or an explicitly unavailable operation—not a
   reason to infer behavior, use stale data, or switch providers.

### Candidate provider capabilities — inference

A later contract may need explicit capabilities for:

- resolving an explicitly configured stable live logical identity;
- reading complete rich content with an authoritative revision;
- applying completion without erasing content;
- creating a dated immutable snapshot;
- verifying snapshot durability and fidelity;
- conditionally mutating the live page against a revision;
- preserving or reporting unsupported rich constructs;
- reading archive history without allowing mutation;
- enforcing owner and shared-principal authorization;
- exporting content and history for portability;
- correlating operations for audit and idempotent recovery.

A provider that lacks a capability required by an operation should reject that
operation clearly. “Best effort” must not mean silently losing content.

### Candidate channel responsibilities — inference

A channel adapter may need to carry an authenticated actor, requested intent,
conversation context, confirmation state for safety-critical operations, and an
idempotency or correlation token. It may render a projection of rich content, but it
must not overwrite authoritative content with a lossy rendering. If a channel cannot
faithfully display a construct, an explicit limitation or link to the authoritative
view is preferable to silent flattening.

Whether Teams begins with strict commands, natural-language interaction, adaptive
forms/cards, or a mixture remains open. Natural language must not turn an ambiguous
utterance into a rollover or destructive-looking cleanup without explicit intent.

### Illustrative contracts — inference, not settled APIs

```text
AuthoritativeContentProvider capabilities
    ResolveConfiguredLiveIdentity
    ReadCompleteContentWithRevision
    ApplyCompletionWithoutDeletion
    CreateImmutableArchive
    VerifyArchive
    ConditionalCleanup
    ReadArchiveHistory
    EnforceExplicitAccess
    ExportPortableHistory

RolloverRequest
    operation identity
    authenticated actor
    configured live logical identity
    expected authoritative revision (if already known)
    explicit user intent and confirmation
    requested archive date/time context

RolloverResult
    operation identity
    archive identity
    captured source revision
    resulting live revision
    verification evidence reference
    completed | failed-closed | reconciliation-required

ConversationChannel
    receive authenticated intent
    request explicit confirmation when required
    present semantic content and completion state accessibly
    present actionable failures without changing authority
```

```text
illustrative rollover flow

require explicit user intent
require configured authoritative provider
require declared rollover capabilities

source := provider.readComplete(liveIdentity)
archive := provider.createImmutableArchive(operationId, source, dateContext)
verification := provider.verifyArchive(archive, source)

if verification is not conclusive:
    fail closed; do not modify live content

if provider.currentRevision(liveIdentity) conflicts with source.revision:
    fail closed; do not clean live content

provider.cleanCompletedConditionally(
    liveIdentity,
    source.revision,
    completionMarksRepresentedIn(verification))

verify authoritative postcondition
record privacy-conscious audit correlation
```

The pseudocode intentionally omits storage, protocol, SDK, and language choices. The
exact meaning of “conclusive verification” is a major open question.

## Constraints

### Reliability and consistency

#### Confirmed

- Snapshot-before-cleanup is absolute.
- Snapshot verification failure or ambiguity fails closed.
- Rollover must be idempotent or recoverable.
- Concurrency must be detected; content and history must not be lost through a partial
  operation.
- The authoritative provider must not be silently replaced, bypassed, or contradicted.
- Archives remain immutable and uncleaned.

#### Inferred consequences to validate

- Reliability is more important than rollover latency.
- Provider APIs must expose enough identity, revision, durability, and fidelity
  evidence to enforce the invariants; otherwise rollover cannot be offered safely.
- Retrying the same operation must be distinguishable from initiating a new rollover.
- A verified-archive/uncleaned-live intermediate state is safe and recoverable; a
  cleaned-live/unverified-archive state is forbidden.
- Operational caches, if any are later chosen, cannot become mutation authority or a
  hidden fallback and must not present stale state as authoritative success.

### Security and privacy

#### Confirmed

- Content is private to the owner by default.
- Sharing is explicit.
- The configured provider is authoritative.
- Historical screenshots and pages are private source material until consent and
  redaction make selected samples suitable for durable use.

#### Inferred constraints to validate

- Use least-privilege access to the explicitly configured account, notebook, section,
  page, and sharing scope.
- Authenticate both provider operations and channel actors; do not equate presence in
  a conversation with authorization.
- Keep credentials, tokens, private page content, and sensitive hyperlinks out of
  logs, diagnostics, fixtures, generated tests, and model state.
- Audit sharing, mutation, completion, rollover, and authorization failures without
  copying unnecessary private content into the audit trail.
- Preserve or strengthen access controls on archives; a rollover must not broaden
  visibility.
- Require explicit confirmation for rollover if conversational ambiguity could cause
  cleanup.
- Define revocation behavior and ensure cached channel views do not continue to grant
  access after revocation.

Exact tenant, account, notebook, section, identity, consent, and authentication choices
are open; no credential or secret is required at the SEED stage.

### Rich-content fidelity

- Confirmed observed constructs include headings, numbered and bulleted lists, nested
  bullets, hyperlinks, dates or month groupings, and strikethrough.
- The full construct inventory across more than ten years is unknown.
- Rollover's “complete copy” requires preservation of meaningful rich content, not
  merely extracted plain text.
- **INFERENCE:** a provider or operation that cannot round-trip a present construct
  should report that limitation and block a fidelity-critical mutation rather than
  silently discard or flatten content.
- **INFERENCE:** channel rendering may be a clearly identified projection, but the
  channel must not feed a lossy projection back as if it were the authoritative page.
- Exact treatment of tags, checkboxes, attachments, embedded files, images, tables,
  ink, formatting, links, metadata, and provider-specific objects remains open.

### Import, history, and auditability

- More than ten years of OneNote pages are valuable history and research material.
- Existing archives must not be mutated merely to normalize them for a new product.
- Historical samples used for discovery or tests require consent, minimization, and
  redaction.
- **INFERENCE:** imports should retain provenance, original ordering or timestamps
  where meaningful, and a distinction between source artifacts and synthetic test
  fixtures.
- **INFERENCE:** rollover audit evidence should correlate actor, explicit intent,
  operation identity, provider identity, live logical identity, source revision,
  archive identity, date/time context, verification result, cleanup result, and any
  reconciliation.
- Audit evidence must support investigation without becoming a second authoritative
  copy of private TTHP content.
- Exact retention, export, import, and audit-storage policy remains open.

### Accessibility

- Strikethrough is the confirmed completion representation, but visual styling alone
  may not be perceivable to every user.
- **INFERENCE:** Teams and any later channel should expose completed state
  semantically to assistive technology while preserving strikethrough in the
  authoritative content.
- **INFERENCE:** meaningful headings, list nesting, link text, reading order, keyboard
  operation, and explicit status/error messages should survive channel projection.
- Accessibility success criteria and testing standards remain to be selected; this
  SEED does not choose a UI toolkit.

### Portability and compatibility

- The content-provider boundary must be pluggable; OneNote proves the first provider
  but does not define the domain.
- The channel boundary must be pluggable; Teams proves the first channel, while
  WhatsApp and Telegram remain later adapters.
- Domain behavior may not depend on provider or channel names, title patterns, object
  shapes, parameter positions, known section counts, or other inferred conventions.
- Capabilities and identities must be explicit and authoritative.
- **INFERENCE:** a portable export should preserve domain semantics, rich content or
  loss declarations, stable relationships, archive immutability, provenance, and
  completion state. A neutral interchange representation is not selected here.
- Replacement-provider migration and authority handoff require an explicit future
  contract; silent dual-write or failover is forbidden.

### Performance and scale

- **CONFIRMED:** no response-time, throughput, history-size, item-count, tenant-count,
  or concurrency target has yet been supplied.
- **INFERENCE:** ordinary reads and edits should feel suitable for conversation, but
  rollover must not trade correctness or fidelity for latency.
- **OPEN:** representative history size, rich-content size, active-user scale,
  rollover frequency, concurrent-user behavior, and measurable success targets.

### Architecture and technology

- No `ARCxxx` exists in the TTHP repository.
- The local Spec Kit constitution is still an unratified placeholder and supplies no
  product architecture or stack decision.
- Per local standards, long-lived architecture is derived only after bridging code
  exists.
- This SEED therefore chooses no application language, framework, hosting model,
  persistence technology, bot framework, protocol, SDK, or deployment topology.
- Boundaries and invariants recorded here constrain later choices without pretending
  to be an architecture decision.

### Deadline and commercial constraints

- No deadline, budget, pricing model, service-level objective, or commercial model is
  confirmed.
- Public MIT publication is confirmed.

## Representative source snippets

### Sanitized observed page shape

This is a structural sketch, not a canonical schema or required section order:

```text
Stable live page: TTHP Stuart

Priorities
1. <active item>
2. ~~<completed item>~~

Top of Mind
- <topic>
  - <nested detail or hyperlink>

Timeline
<month or date grouping>
- <event, commitment, or context>

Hygiene
- <important but not currently urgent work>
```

The dated `02/21/2022` screenshot shows these four headings, but one page cannot prove
that order, exact spelling, or layout is universal across the historical corpus.

### Sanitized live-and-archive shape

```text
One stable live logical TTHP at the head
    TTHP Stuart

Dated immutable archives (examples span roughly 2015–2025)
    <dated snapshot>
    <dated snapshot>
    ...
```

The concrete title is evidence, not a lookup convention. A product must use explicit
configured identities rather than discovering the live page by matching `TTHP`, a
person's name, a date format, or its position.

## Related workshop — context but outside product scope

### Confirmed facts and choices

- A separate public MIT repository, `stuartpa/engloop-workshop`, exists for an all-day
  workshop.
- The workshop will teach EngLoopKit with SEK by having every participant implement
  their own TTHP.
- It is a practical vehicle for sharing the SQL Server engineering culture described
  in this SEED.
- The workshop remains related to, but outside, the TTHP product scope.

### Repository observations

- `../engloop-workshop/README.md` describes the complete participant journey: seed,
  bridging code, architecture, SEK model, CORD exploration, generated tests, and the
  coverage loop.
- It explicitly says participants make their own product, provider, channel, and
  experience choices rather than clone one prescribed implementation.
- Its local standards use a separate numbering registry. No workshop SEED is created
  by this TTHP gathering task.

Workshop audience and prerequisites remain open for coordination, but must not drive
application-specific behavior into the TTHP domain.

## Prior art and source register

| Source | Evidence type | Extracted relevance |
|---|---|---|
| `README.md` | REPOSITORY OBSERVATION | Defines the four TTHP views, TTH→P relationship, strikethrough/no-delete rule, live-plus-archive rollover, OneNote/Teams initial direction, EngLoopKit/SEK use, and workshop relationship. |
| `engloop/standards.md` | REPOSITORY OBSERVATION | Sets `engloop/` as artifact root; requires monotonic allocation before creation; says SEEDs gather rather than specify; separates facts from inferences; defers architecture until bridging code; forbids narrative readiness claims. |
| `engloop/numbering-registry.md` | REPOSITORY OBSERVATION | Global source of numbering truth. `SEED001` was allocated before this file was created. No SP, BRG, ARC, MDL, CRD, COV, incident, post-mortem, or refactor number has been allocated. |
| `engloop/README.md` | REPOSITORY OBSERVATION | Describes the durable engineering-loop artifact root and the intended folders for future memory. |
| `.specify/extensions/engloopkit/commands/speckit.engloopkit.seed.md` | REPOSITORY OBSERVATION | Installed Stage 0 workflow: cast a wide net, collect ask/prior art/constraints/snippets/questions, create exactly one self-contained SEED, and verify what/why/for whom/constraints before Stage 1. |
| `.specify/extensions/engloopkit/templates/SEED-template.md` | REPOSITORY OBSERVATION | Supplies the base sections expanded by this document and labels a SEED as raw material rather than a spec. |
| `.specify/memory/constitution.md` | REPOSITORY OBSERVATION | Still contains placeholders; no ratified architecture, technology, or product principles can be inferred from it. |
| `LICENSE` | REPOSITORY OBSERVATION | Contains the MIT License with 2026 copyright attribution to `stuartpa`. |
| `../EngLoopKit/docs/engineering-loop.md` | REPOSITORY OBSERVATION | Defines Stage 0 as durable raw material, Stage 1 as bridging code, architecture only after bridging, then SEK modelling, CORD exploration, coverage, and operations/evolution loops. |
| `../SEK/README.md` | REPOSITORY OBSERVATION | Describes provider-neutral model programs, CORD scenarios, finite-state exploration, generated tests, and conformance testing. It supports eventual modelling of rollover states and invariants but does not itself prove TTHP readiness. |
| `../engloop-workshop/README.md` | REPOSITORY OBSERVATION | Confirms the separate all-day workshop and participant-built TTHP journey through EngLoopKit and SEK. |
| `../engloop-workshop/engloop/standards.md` | REPOSITORY OBSERVATION | Confirms the workshop maintains separate durable memory and numbering; it must not share this product's SEED counter. |
| Stuart's narrative in the 2026-07-10 conversation | CONFIRMED FACT / CHOICE | Primary source for product history, terminology, cultural purpose, domain invariants, MVP provider/channel, authority, privacy, publication, and scope. Relevant material has been extracted inline throughout this SEED. |
| Screenshots supplied in the conversation | SCREENSHOT OBSERVATION | Evidence for long-running dated pages, a stable live page, four visible sections, nested/list/link/date structures, and strikethrough. Not yet durable or safe as fixtures. |
| Historical OneNote corpus | OPEN SOURCE MATERIAL | More than ten years of examples exist, but consented/redacted samples or exports have not yet been gathered into the repository. |
| Git/GitHub setup on 2026-07-10 | REPOSITORY OBSERVATION | The local repository was initialized on `main`; public `stuartpa/tthp` was created; and `origin` points to `https://github.com/stuartpa/tthp.git`. Initial commit `5737ea5` matched local `HEAD`, upstream, and remote `main`; GitHub reported public visibility, `main` as default, and the MIT License. |

No existing TTHP implementation code, SP specification, ARC decision, MDL model, CRD
exploration, COV report, incident, post-mortem, or durable historical fixture was found
in the local TTHP repository at gathering time.

## External and historical material still to gather

The user narrative above is the current primary historical source. It references the
SQL Server team's mid-2000s practices, Yukon, WinFS, the Aliso Viejo office, Azure SQL
Data Warehouse, Synapse, Microsoft Fabric, David Campbell, and Peter Spiro. This SEED
preserves those references as Stuart's account; independent publication research,
quotations, dates, photographs, or corporate records have not yet been supplied.

High-value future gathering material includes:

- consented and redacted OneNote pages from different years and usage phases;
- a provider-native export of representative live and archive pages;
- examples containing the richest constructs actually used;
- examples before and after a real rollover;
- examples of edits that do and do not trigger a rollover decision;
- anonymized stories from other people who used TTHP, with consent;
- any existing written guidance Stuart gave to users over the past decade;
- workshop learning objectives once they are separately gathered.

These sources should enrich this SEED or later research memory without exposing
private names, events, links, account identities, or confidential work.

## Open questions

These questions deliberately exclude choices already confirmed above.

### Provider identity, authentication, and authority

- [ ] Which exact OneNote tenant, account, notebook, section, and page identity will
  the MVP use, and how are they configured without title or shape inference?
- [ ] Which owner and service authentication/consent flow is acceptable, and what is
  the least privilege needed for live reads, edits, archive creation, verification,
  and sharing?
- [ ] What authoritative revision, conditional-write, immutable-copy, and read-back
  capabilities are actually available for the selected OneNote surface?
- [ ] What evidence is sufficient to declare a rich-content archive durably created
  and verified?
- [ ] May operational idempotency and audit metadata live outside OneNote, and if so,
  what prevents it from becoming a second content authority?

### Rollover details

- [ ] What date/time appears in an archive name, which timezone governs it, and how
  are two legitimate rollovers on the same day named without guessing or collision?
- [ ] Which live-page edits are allowed without rollover? Does “changed
  significantly” need human guidance while remaining explicit user intent?
- [ ] The confirmed rule says archives are never edited. Should the specification make
  that prohibition absolute even for typo, privacy, legal, or administrative
  correction, or is an explicitly governed exceptional amendment mechanism ever
  allowed? Any exception would require an explicit change to the confirmed invariant.
- [ ] If a concurrent edit occurs after a verified snapshot, should the archive remain
  as an immutable record of the attempted rollover, and what explicit action resumes
  or supersedes the operation?
- [ ] What is the recovery UX when the archive is verified but live cleanup is
  incomplete or its result is ambiguous?
- [ ] What audit failure policy is required before a rollover may be reported as
  complete?

### TTHP content semantics and fidelity

- [ ] Are the four section names, their order, and their presence strict domain
  structure, customary presentation, or just one historical page shape?
- [ ] What exact OneNote constructs occur in practice and must round-trip: OneNote
  tags, checkboxes, attachments, embedded files, images, ink, tables, equations,
  audio/video, custom formatting, links, page metadata, or other constructs?
- [ ] Can one content block participate in more than one TTHP perspective, and are
  priorities copied, linked, promoted, or independently authored?
- [ ] Besides strikethrough, are there provider-native completion tags or metadata that
  must remain synchronized without changing the visible domain rule?
- [ ] How should portable export represent constructs that another provider cannot
  preserve exactly?

### Teams experience

- [ ] Should the initial Teams experience use explicit commands, natural language,
  forms/cards, or a combination?
- [ ] Which operations require confirmation, especially completion, sharing, and
  rollover?
- [ ] Which proactive reminders or notifications, if any, are desired, and how are
  quiet hours, timezone, privacy, and notification fatigue handled?
- [ ] How should a Teams projection communicate rich content it cannot display fully
  without becoming a lossy source of truth?
- [ ] What conversational behavior is expected when intent is ambiguous or the
  authoritative provider is unavailable?

### Sharing, security, and lifecycle

- [ ] Which explicit sharing roles exist—viewer, contributor, delegate, co-owner, or
  others—and which operations may each perform?
- [ ] Is sharing granted to individual identities only, or also to groups, chats,
  teams, or organizations?
- [ ] How quickly must revocation take effect across provider and channel views?
- [ ] How should immutable TTHP history interact with account closure, privacy-law
  requests, legal holds, or an owner's exceptional need to remove sensitive data?
- [ ] What security, privacy, accessibility, compliance, and threat-model standards
  must become measurable acceptance criteria?

### Historical corpus, import, and research

- [ ] Which historical pages may be sampled or exported, who must consent, and what
  redaction process makes them safe for fixtures, documentation, or public research?
- [ ] Is the MVP expected to operate directly on the existing OneNote corpus, import
  selected history, index it, or initially touch only the stable live page and new
  archives?
- [ ] How are provenance and fidelity checked for historical imports or future
  provider migrations?
- [ ] Are synthetic fixtures sufficient for automated tests after real samples inform
  the construct inventory, or are protected integration fixtures required?

### Success, scale, publication, and workshop coordination

- [ ] What user outcomes define MVP success, and which are qualitative versus
  measurable?
- [ ] What history size, item/page size, rollover frequency, active-user count,
  concurrent-user count, response time, and reliability targets should tests cover?
- [ ] What is the intended release and contribution process for the public MIT
  project?
- [ ] Who is the workshop's exact audience, what prerequisites do participants need,
  and how much of the TTHP domain versus EngLoopKit/SEK should the all-day agenda
  teach? These answers belong to the separate workshop effort, not this product spec.

## Inferences to carry forward, not silently promote to facts

1. The stable live identity and immutable archives suggest an append-oriented history
   with a mutable head, but this is a domain metaphor rather than a selected storage
   architecture.
2. Rollover is the highest-risk behavior and is a strong first candidate for a small
   SEK model because its state space includes interruption, retry, verification, and
   concurrency transitions with crisp safety invariants.
3. Rich-content fidelity is part of correctness, not presentation polish, because a
   rollover that drops unsupported content violates the complete-snapshot rule.
4. Explicit provider capabilities are likely to determine whether rollover can be
   safely supported on a given provider; pluggability does not imply every provider
   supports every operation.
5. The service may need non-content operational metadata for idempotency and audit,
   but that metadata must be carefully bounded so it cannot become a hidden TTHP
   source of truth.
6. Conversational natural language is helpful for capture and retrieval but unsafe as
   the sole evidence of intent for rollover until ambiguity and confirmation behavior
   are specified.
7. Completion needs a semantic representation at adapter boundaries even though
   strikethrough remains its confirmed visible representation; otherwise accessibility
   and provider portability may depend on parsing style.
8. Existing dated archives are research evidence, not automatically normalized
   product records. The product should learn from them without rewriting them.
9. The workshop should consume the durable product-domain lessons while allowing each
   participant to choose a different implementation; it should not force workshop
   simplifications into the reference product.

## Ready-for-specify checklist

- [x] What is being built is clear at Stage 0: a provider- and channel-pluggable TTHP
  product, first proven with OneNote and Teams.
- [x] Why it matters and for whom are captured, including the historical and cultural
  motivation.
- [x] Confirmed facts, confirmed choices, observations, and inferences are visibly
  separated.
- [x] Core domain semantics and absolute rollover invariants are captured.
- [x] Reliability, security/privacy, rich-content fidelity, import/history,
  auditability, accessibility, portability, compatibility, performance unknowns, and
  architecture constraints are captured.
- [x] Initial MVP direction and non-goals are captured without choosing an application
  stack.
- [x] The provider/channel boundary and missing-capability fail-closed rule are
  captured without settling an API.
- [x] A `/speckit.specify` run can begin from this SEED without access to the original
  chat; unresolved matters are explicitly carried as questions rather than hidden.
- [ ] Exact OneNote tenant/account/notebook/section/page identities, authentication,
  concurrency, immutable-copy, and verification capabilities are known.
- [ ] Consented/redacted historical samples or exports are durably available and the
  real rich-content construct inventory is understood.
- [ ] Teams interaction details, sharing roles, accessibility criteria, success
  measures, and representative scale targets are agreed.
- [x] The public GitHub repository exists and the local `origin` is configured.
- [x] The initial `main` push and its upstream tracking are verified.
- [ ] The contribution and release process is defined.
- [ ] Gathering has been reviewed with Stuart and this document's status can move from
  `GATHERING` without erasing the remaining questions.

This checklist is about the quality of Stage 0 memory, not product readiness. TTHP may
be specified and built only as bridging work next; readiness remains unavailable until
later EngLoopKit architecture, SEK model/explore/conformance, coverage, and test gates
produce evidence.
