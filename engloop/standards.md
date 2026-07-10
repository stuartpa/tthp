# TTHP EngLoopKit document standards

- **Status:** Active
- **Artifact root:** `engloop/`
- **Authority:** EngLoopKit's documents-are-memory convention

Every durable engineering-loop artifact is named:

> `<PREFIX><NNN>_<short-title>.md`

Numbers are zero-padded, monotonic, and never reused. The appropriate global counter
in [`numbering-registry.md`](numbering-registry.md) must be incremented **before** a
new document is created.

## Prefixes and locations

| Prefix | Meaning | Location | Scope |
|---|---|---|---|
| `SEED` | Gathered source material for a delivery loop | `engloop/seeds/` | Global |
| `SP` | Spec Kit feature specification | `specs/` | Global |
| `BRG` | Bridging-stage implementation record | `engloop/bridging/` | Global |
| `ARC` | Long-lived architecture decision | `engloop/architecture/` | Global |
| `MDL` | SEK model description | `engloop/models/` | Global |
| `CRD` | CORD exploration description | `engloop/cord/` | Global |
| `COV` | Coverage/readiness evidence | `engloop/coverage/` | Global |
| `IN` | Incident record | `engloop/incidents/` | Global |
| `PM` | Post-mortem | `engloop/postmortems/` | Global |
| `REF` | Refactor decision | `engloop/refactors/` | Global |
| `MIT` | Incident mitigation | Within its `IN` document | Local |
| `LRN` | Post-mortem learning | Within its `PM` document | Local |
| `RPI` | Post-mortem repair item | Within its `PM` document | Local |

## Governing rules

1. A SEED gathers facts, source material, constraints, inferences, and questions; it
   is not a premature product specification.
2. Facts and confirmed decisions must be distinguishable from inferences.
3. Architecture decisions are derived only after bridging code exists.
4. Domain behavior is modelled with SEK and explored through CORD before readiness is
   claimed.
5. Readiness is the output of EngLoopKit's coverage gate, never a narrative claim.
6. Incident mitigations stabilize; permanent repairs return through a delivery and
   verification loop.