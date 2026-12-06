# src/ — empty by design

No executable code yet. This folder is the shape of the build, not the build.

## Trainable AI — 6 (7 if input is counted as two modules)

1. `generator.py` — proposes actions, only one that can act
2. `critic.py` — scores, vetoes, requests revision, never acts directly
3. `left_moral.py` — rules, duty, logic
4. `right_moral.py` — empathy, consequences, context
5. `memory.py` — episodic memory, rapid learning ("I've been here before")
6. `input_perception.py` — one trainable job split across two modules (left eye / right eye) that have to agree

Train them together, in the same grid world with the same reward structure, not separately and then bolted together.

## Near-AI, dumb code written once, never trained — 6

1. Autonomic layer (brainstem clock 60 Hz, cerebellum coordinator, hypothalamus resource manager, heart / battery / temperature)
2. Battery / thirst gate (PROM, thresholds e.g. 20% and 5%)
3. Temperature gate (PROM, throttle at X, shutdown at Y)
4. Harm AND gate / output gate — multi-signature verifier
5. Input gate / sensor verifier — checks the two input modules agree
6. Frequency / key manager — PROM holding keys, IDs, 12+4 packet format

Total: ~12–13 components, but only 6–7 need training.

## Comms

Per-module outbox / inbox text files, structured packets only (12-bit output + 4-bit ID), no shared memory, no direct function calls between modules, no peeking at each other's weights. Text file = permanent log; cmd prompt = live view.
