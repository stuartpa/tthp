# TTHP

TTHP is a durable personal and engineering-management system built around four
connected views:

- **Top of Mind** — what currently needs attention.
- **Timeline** — commitments and events in time.
- **Hygiene** — recurring or easily neglected work which causes trouble when left
  undone.
- **Priorities** — what follows from considering the other three together.

It is sometimes written **TTH→P**: Top of Mind, Timeline, and Hygiene lead to the
day's Priorities.

The defining rule is that completed work is struck through, not deleted. When the
live TTHP changes significantly, rollover preserves a complete, dated, immutable
snapshot before completed items are removed from the stable live page.

This repository will turn the practice into a provider- and channel-pluggable product.
The first concrete provider is Microsoft OneNote and the first conversational channel
is Microsoft Teams. OneNote remains authoritative in the first release.

## Engineering loop

TTHP is being built with [EngLoopKit](https://github.com/stuartpa/engloopkit) and
[SpecExplorerKit (SEK)](https://github.com/stuartpa/sek).

- Stage 0 memory: [`engloop/seeds/SEED001_tthp.md`](engloop/seeds/SEED001_tthp.md)
- Artifact conventions: [`engloop/standards.md`](engloop/standards.md)
- Monotonic counters: [`engloop/numbering-registry.md`](engloop/numbering-registry.md)

The initial seed deliberately remains a gathering document while historical TTHP
pages are studied. It records confirmed invariants separately from design inferences.

## Related workshop

The companion [EngLoopKit Workshop](https://github.com/stuartpa/engloop-workshop)
uses participant-built versions of TTHP to teach the complete EngLoopKit and SEK
workflow in an all-day, hands-on format.

## License

[MIT](LICENSE)