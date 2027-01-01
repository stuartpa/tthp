# TTHP

**Top of Mind, Timeline, Hygiene → Priorities.** A Microsoft 365 Copilot skill for running a job: capture what is on your mind, dated commitments and recurring upkeep, turn them into one owner-ordered priority list, and track numbered swim lanes, memories, ideas, reading and things to listen to or watch. Every change is saved as a new append-only file in a folder you own; nothing is overwritten.

Built and released by [copilot-plugins-factory](https://github.com/stuartpa/copilot-plugins-factory).

## Install

1. Download `tthp-<version>.zip` from the [latest release](https://github.com/stuartpa/tthp/releases/latest). Skills require Microsoft 365 Copilot (Premium).
2. For an upgrade, open Copilot **Plugins**, remove the existing `tthp` skill, refresh and confirm it is gone. Skip this for a first install.
3. Choose **Plugins > Add > Upload** and upload the ZIP once.
4. Refresh and confirm exactly one `tthp` entry remains and is switched on.
5. In a new chat, ask `tthp what version are you?` and confirm it reports the release version.

Your TTHP data lives in your own folder (Events/ and Snapshots/) and is not part of the package; upgrading does not touch it.

## Use

Say **TTHP help** or **what can I say?** to see the full command vocabulary. Capture items with **TOM: …**, **TL: date | text**, **HY: … | cadence**, **P: …**, **SL: …**, **MEM: …**, **IDEA: …**, **READ: note URL** or **POD: note URL**. See [SKILL.md](skills/tthp/SKILL.md) and the [machine-readable vocabulary](skills/tthp/references/vocabulary.json).

Hygiene IDs use **HY1**, **HY2**, and so on. Older **H1**-style references still work; `H:` is not a capture prefix.

## Develop

```
python skills/tthp/scripts/test_tthp_store.py
python -m unittest discover -s tests -v
```

To release, bump `version` in `plugin.yaml` and the `Plugin version` line in `SKILL.md`, and add matching sections to `CHANGELOG.md` and `skills/tthp/references/changelog.md`. A push to `main` runs the tests and factory checks, then publishes a versioned ZIP.
