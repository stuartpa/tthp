# Numbering registry

Single source of truth for TTHP's EngLoopKit counters. Increment the relevant global
counter here before creating the corresponding artifact. Artifact root: `engloop/`.

## Global counters

| Prefix | Last used | Notes |
|---|---|---|
| `SEED` | `SEED001` | Assigned to the initial TTHP gathering seed |
| `SP` | `SP000` | No specifications yet |
| `BRG` | `BRG000` | No bridging records yet |
| `ARC` | `ARC000` | Architecture follows bridging code |
| `MDL` | `MDL000` | No SEK model descriptions yet |
| `CRD` | `CRD000` | No CORD explorations yet |
| `COV` | `COV000` | No coverage reports yet |
| `IN` | `IN000` | No incidents yet |
| `PM` | `PM000` | No post-mortems yet |
| `REF` | `REF000` | No refactor decisions yet |

## Local counters

`MIT`, `LRN`, and `RPI` reset inside their parent incident or post-mortem and are
tracked in that parent document rather than here.