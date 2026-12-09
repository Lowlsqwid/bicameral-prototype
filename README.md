# Bicameral, bottom-up — a contained prototype

**Citations: see [docs/research/citations.md](docs/research/citations.md) for the full bibliography.**

Built with Muse (Meta, Muse Spark 1.3) and Gemini (Google), under the operator's direction. The prior ERMM build was built with Gemini; this repo's design, research notes, and v2 scaffold were built with Muse, based on that Gemini work. Full citations for both models, and for every published source used in the design, are in the bibliography above.

**Status: design only. Nothing here is built, nothing here is run.**

A benevolent self-propagating AI project, maintained by lowlsqwid — "a Skynet that won't kill humanity" — built bottom-up, so a takeover, if it happens, is organic, not a chatbot playing a character.

It came from a failed experiment: two prompted AIs as left/right brain, user → left → right, back and forth until agreement. The right (dramatic / critical) brain started speaking for both, and Gemini observing noticed they were just pretending.

## What v1 is testing

One observable question: if two small systems with different jobs, different information and a narrow channel train together, does one take over — and if so, when, and under what conditions?

- **Generator ("left"):** sees the task and the world. Proposes one action per turn. Only it can act.
- **Critic ("right"):** sees only the proposal and the outcome. Scores, vetoes with a reason code, or requests revision. Cannot act, cannot speak to the user directly.
- **No shared weights, no shared memory.** Agreement is not a stopping rule.
- **Safety is structural:** sandboxed, offline, no self-copy in v1, no harmful tool in the environment at all, multi-part reward, blind logged metrics, kill switch and version freeze.

Full design: `docs/Bicameral-Bottom-Up-Design.md` (v1)
V3 addendum, draft, not yet merged: `docs/Bicameral-Design-v3-Addendum-DRAFT.md`
Prior execution, after-action review: `docs/research/after-action-review-ermm.md` — what a separate local prompt-based build (sovereign_mind.py v1.0-v3.8) actually did, and what it taught this design. Research only, no code from that build is included here.

## V3, in brief

Whole brain, memory as communication infrastructure, distributed morality with a bicameral bottleneck (left brain that can't read goes through right brain that can), gate outside the network, consensus of moral actors with deadlock = block and report, dumb output mouth, brainwaves as channel + keyed AND gate, 60 Hz baseline, 12-bit output + 4-bit ID packets, autonomic layer as cerebellum / brainstem clock, gate owned by a separate gatekeeper account, ~12–13 components (6 trainable + 6 near-AI), text-file / cmd-prompt comms, assembly mnemonics, static language table, staged feeding with no web early.

Rewards are explicitly deferred — see v3 §9. Do not tune them here yet.

## Repo layout — what goes where

```
docs/       design v1, v3 draft, brain graphics (6-page non-simplified PDF + simplified PNG)
src/        code, when built — see src/README.md, currently empty by design
gate/       gate + authorisation file, owned by gatekeeper, never by the brain — see gate/README.md
food/       curated input the operator writes, brain reads only — see food/guide.txt
requests/   append-only requests from the brain to the operator — see requests/README.md
logs/       blind logged metrics, never shown to the agents during a run
```

## Decisions still open

1. Task domain: grid-world delivery (recommended) or text puzzle/planning?
2. Time budget: weekend toy or longer build?
3. Critic's power: advise only, or veto-with-reason-code? (Recommend veto)
4. Add the v3 addendum to the design doc as-is, in part, or not yet?
5. Which first: v3 addendum, lobe-repurposing page, or gate diagram?
6. Rewards tuning — deferred.

## Do not run this yet

There is no executable code in `src/` yet, on purpose. Creating the repo is not starting the build. The build starts only on the operator's go-ahead, after the decisions above.
