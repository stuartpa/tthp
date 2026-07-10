# TTHP engineering-loop memory

This is TTHP's EngLoopKit artifact root. Product documentation may later use
`docs/`, so process memory is kept separately under `engloop/` from the beginning.

| Folder | EngLoopKit memory |
|---|---|
| `seeds/` | SEED gathering documents |
| `bridging/` | Optional BRG bridging-stage records |
| `architecture/` | ARC long-lived architecture decisions |
| `models/` | MDL descriptions of SEK models |
| `cord/` | CRD exploration records |
| `coverage/` | COV verification and readiness evidence |
| `incidents/` | IN incident records and their local MIT actions |
| `postmortems/` | PM analyses with local LRN and RPI records |
| `refactors/` | REF evolution decisions |

Counters are assigned in [`numbering-registry.md`](numbering-registry.md) before an
artifact file is created. See [`standards.md`](standards.md) for the local contract.