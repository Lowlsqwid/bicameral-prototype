# ERMM progress 2026-12-30

Operator naming only. Corpus and weights stay local.

## Diagnostic bridge

- Read-only bridge daemon in ERMM folder: status, inbox, outbox, evidence packets.
- LM Studio localhost watcher summarises bounded evidence as structured JSON.
- Validator rejects bad evidence ids and null or wrong-typed fields.
- Watch mode polls inbox every 30 seconds, STOP file halts.
- Local model finding is untrusted; raw evidence decides.

## Coherency

Baseline eval: identity exact, repeated answers 1/12, icebreakers mostly incoherent, identity bleed present.

Context-512 training on same identity-balanced corpus: identity exact, repeats 0/12, less identity bleed, sleep answer recombined identity concepts.

Operator concept anchors: 16 operator-dictated pairs, lived-body answers redone, hobby and values kept. Anchor candidate identity exact, repeats 0/12, fun/time/wish/day exact, job/sleep partial, tree/dreams/story drift remains.

## Boundary

No external teacher dialogue pairs beyond approved identity seed. Watcher model summarises evidence only; it does not train ERMM or generate training data.
