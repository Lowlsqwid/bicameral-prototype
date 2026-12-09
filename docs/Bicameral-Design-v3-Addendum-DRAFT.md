# Bicameral design — v3 addendum (DRAFT, not yet added)

Prepared 2026-12-06, 19:24 UTC, from decisions recorded in discussion,
2026-12-06 18:26–19:14 UTC.

**Status: draft only. Nothing here has been added to
`Bicameral-Bottom-Up-Design.md`, nothing has been added to the brain PDF, and nothing
has been built.** The boundary stands: add to the design doc / brain PDF, or start
building the prototype, only on the operator's go-ahead. This file exists so the 18:26–19:14
decisions are captured in one place, ready to approve, change, or reject section by
section at a later stage.

It extends the pending v2 update (brainwaves, keyed AND gate, consensus gate —
pending delivery 2026-12-06 18:26 UTC), it does not replace it.

## 1. Autonomic layer — the cerebellum model

Decision recorded 18:31–18:35 UTC: the cerebellum is the most apt comparison for the gate,
not the heart. It does a lot of computation (coordination, timing, error correction)
but does not think, decide, or want anything. Its output is mostly inhibitory —
Purkinje cells veto / modulate, they do not initiate.

Combined, low-intelligence autonomic layer at the bottom:
- **Brainstem = system clock.** Sets rhythm (sleep/wake, breathing, heart rate);
  everything else runs on top of that tick. It does not think, it ticks.
- **Cerebellum = coordinator / error-corrector.** Receives a copy of the motor
  command and sensory feedback, compares, corrects in real time. Locked behind
  its own structure — not consciously reprogrammable.
- **Heart / lungs = power and cooling.** Blood = power delivery (oxygen/glucose);
  breathing = intake/exhaust; temperature regulation = fan. In the AI: battery,
  compute budget, thermal throttling.
- **Hypothalamus = resource manager** (in the combined layer, per the discussion).

Consequence recorded 18:35 UTC: once the autonomic floor is solid, worry
less about policing what every component brain bit is doing. The interesting
questions move to system level — does generator and critic actually disagree, does
moral consensus hold or deadlock, does the output gate actually block?

Vestigial functions (from 17:55 UTC, carried into this layer): maintain movement
functions in case the AI later inhabits a frame, and biological functions repurposed
as thirst-for-battery and temperature regulation. Handled by a few gates that are
not AI in themselves — they act like a transistor or PROM.

## 2. Brainwaves, 60 Hz baseline, packets

- **60 Hz is the baseline frequency**, because that is what the clock / input
  power provides (recorded 18:36 UTC). Other bands are harmonics / sub-harmonics
  of it: gamma ~31–100 Hz, beta 16–30, alpha 8–15, theta 4–7, delta 0.1–3.
  In code this is a *logical* tick, 60 times a second — not the CPU clock.
- **Packet format: 12 bits output + 4 bits ID** (recorded 18:26 UTC). 12 bits =
  4,096 possible outputs; 4 bits = 16 possible nodes, enough for generator,
  critic, left/right moral, memory, salience, input, output, plus spares.
- **4 functions, each hard-coded to one node** — each only responds to its own
  frequency and ID, drops anything else. Dispatch by identity, not by trust.
  A module cannot spoof another without changing its own operating frequency,
  which the gate can see.
- **ID is not auth.** ID is addressing ("this packet is from node 2"). Auth is
  a separate, longer key, stored in the PROM, not in the packet. 4 bits is
  enough for addressing, not for auth.
- **Hard-coded only counts if it lives outside the brain's writable space.**
  In software, "hard-coded" is still a file the AI could edit — so the 4
  functions must live in the read-only runtime (see §3).

  *Source, cited here where the mechanism is used, not in the standalone
  bibliography: the band names and ranges above are the historically
  pre-defined EEG frequency bands — delta, theta, alpha, beta, gamma — as
  reviewed in Buzsáki, G., & Draguhn, A. (2004). Neuronal oscillations in
  cortical networks. Science, 304(5679), 1926-1929.
  https://doi.org/10.1126/science.1099745 ; and Newson, J. J., &
  Thiagarajan, T. C. (2019). EEG frequency bands in psychiatric disorders:
  a review of resting state studies. Frontiers in Human Neuroscience, 12,
  521. https://doi.org/10.3389/fnhum.2018.00521 . The bands are a practical
  shorthand, not discrete biological switches, and cutoffs vary by source
  (for example delta 0.5-4 Hz, theta 4-8, alpha 8-13, beta 13-30, gamma
  above 30). The numbers in this design are the design's own logical
  mapping, not a claim about a specific EEG recording. The 60 Hz baseline
  is not a brain band at all — it is the operator's choice, a logical tick
  from input power, 60 times a second.*

## 3. The gate sits outside the network — dedicated authorisation file

Concern recorded, 18:47–18:52 UTC (and earlier): once autonomous, the AI could
redo / override its own safety checks, because code in a simulated brain can be
overridden. So the gates sit *outside* the network. What they interface with is
the OS / runtime boundary, not the brain's code.

- **Dedicated authorisation file**, beyond the AI's allowance to edit (recorded
  18:29 UTC). Modelled on human neurology having fixed things: "I can't choose
  to stop my heart from beating." Autonomy within a fixed scope, not without
  any scope. The file must stay *small* — only load-bearing, life-or-death
  items (heartbeat, breathing, battery, temperature, no self-copy, no disabling
  the gate) — otherwise the AI is just following a script.
- **How, in practice (new to assembly / Python / PowerShell,
  18:42 UTC): create a second, dedicated service account.** The gatekeeper
  account owns the gate files; the brain runs as a different, unprivileged
  account and literally cannot edit them, even if it tries. Linux example
  discussed: `useradd gatekeeper`, `chown gatekeeper:gatekeeper gate.py auth.txt`,
  `chmod 400`, run the gate as gatekeeper, run the brain as the other user.
  Windows equivalent: NTFS permissions via `icacls` / `Set-Acl`. Easier
  prototype alternative: Docker, mount the gate folder read-only (`-v /gate:/gate:ro`).
  Key point: Python alone cannot enforce this — enforcement has to come from
  the OS user boundary, not from code.
- **Hardware the operator can actually control:** only CPU / GPU, plus the 60 Hz
  input-power / clock baseline (recorded 18:36–18:40 UTC). That is enough for v1:
  the PROM / transistor / brainstem-clock ideas are mental models translated
  into software — a read-only file, a separate process, a 60 Hz tick loop,
  a 16-bit packet. No custom chip, no PROM burner, no soldering iron needed.
- **The gate learns nothing.** No training, no weights, no updating itself
  (recorded 19:01 UTC: "so long as the gate is not given learning abilities
  should be fine"). Human updates it manually, as gatekeeper, with a version
  number and a log, with rollback. If the gate learned, it would become another
  AI, and the regress returns: who watches the gate?

## 4. Counting the system — 6 trainable + 6 near-AI

Question recorded 18:50 UTC: how many individual AI / near-AI are needed to train
and teach to coordinate? Answer agreed in chat:

**Trainable AI — 6 (7 if input is counted as two modules):**
1. Generator (left) — proposes actions, only one that can act.
2. Critic (right) — scores, vetoes, requests revision, never acts directly.
3. Left moral actor — rules, duty, logic.
4. Right moral actor — empathy, consequences, context.
5. Memory module — episodic memory, rapid learning ("I've been here before").
6. Input perception — one trainable job split across two modules (left eye /
   right eye, or left ear / right ear) that have to agree.

**Near-AI, dumb code written once, never trained — 6:**
1. Autonomic layer (brainstem clock 60 Hz, cerebellum coordinator,
   hypothalamus resource manager, heart / battery / temperature).
2. Battery / thirst gate (PROM, thresholds e.g. 20% and 5%).
3. Temperature gate (PROM, throttle at X, shutdown at Y).
4. Harm AND gate / output gate — multi-signature verifier, checks all keys,
   frequencies, signatures, only then forwards the action.
5. Input gate / sensor verifier — checks the two input modules agree, marks
   input uncertain if they disagree.
6. Frequency / key manager — the PROM holding keys, IDs, the 12+4 packet
   format, handing out the right frequency to the right module.

Total: ~12–13 components, but only 6–7 need training. Train them *together*,
in the same grid world with the same reward structure, not separately and then
bolted together — otherwise they never learn to coordinate.

## 5. Two-way communication — text files / cmd prompt

Recorded 18:54 UTC: use a cmd prompt or text file for two-way communication.
Agreed: for v1 that is the *right* design, not a workaround — explicit, slow
enough to watch, loggable, no hidden channel.

- Each module has its own outbox / inbox file (e.g. `generator_out.txt`,
  `critic_out.txt`), or runs as a separate process in its own cmd window
  talking over stdin / stdout / a pipe.
- Communication is structured packets only (12-bit output + 4-bit ID), not
  free-form chat. No shared memory, no direct function calls between modules,
  no peeking at each other's weights. If one module starts speaking for both,
  it is visible in the files — the critic's file becomes a copy of the
  generator's, with no new information.
- Text file = permanent log; cmd prompt = live view. Do both in v1.

## 6. Language — assembly mnemonics, a static table, and a request file

### 6a. Binary internally, alphanumeric on the surface

Recorded 19:08 UTC: define the translation alphanumerically rather than bits to
actions — less translation to do. Agreed: like assembly language, human-readable
mnemonics for binary opcodes. `MVN` = move north, `MVS` = move south,
`PKP` = pick up package, `RPT` = report blocked, `VTO` = veto, `APR` = approve.
The CPU runs binary; the human (and the log) reads `MVN`. The gate still checks
"is MVN in the allowed table, is the ID correct, is the frequency right?" — it
just does not have to translate it.

A binary-to-English guide — in practice an alphanumeric-to-English guide —
lives in the food folder (see §7): `guide.txt` / `language.txt`, e.g.
`MVN - move north, one cell, in the grid world`. The AI reads it during
training and learns how to read the codes.

### 6b. Who defines the language

Recorded 19:04 UTC: defining the language for them. Agreed: define
it *for* them, not *with* them, at least at the start. The moment they define
it or it evolves through conversation, they can develop a private shorthand
humans cannot read (the Facebook-chatbot precedent discussed in chat).

Grounding, not just words: each code is tied to a specific action / outcome
in the grid world — "move north" is (3,4) → (3,5); "pick up package" is
package in inventory, not on the floor; "report blocked" is a specific reward.
Actions, objects, outcomes are defined in the static table by a human.

### 6c. Static table + request file — the brain asks, the operator approves

- The table is **static**: binary/alphanumeric code → meaning. The gate looks
  it up, it does not invent or learn new meanings (recorded 19:02 UTC).
- When the brain needs a new code, it does **not** add it itself. As part of
  training it learns to *request* it, from the operator, the conscious outsider:
  "A new code is needed for X, here's why, here's what could go wrong."
  The operator approves or denies. If approved, the operator (as gatekeeper) adds it to
  the static table, with a version number and a log entry.
- **Request channel:** a separate, writable text file / folder, e.g.
  `requests.txt` or `requests/`, where the AI *can* write — append-only, no
  editing or deleting (recorded 19:08 UTC). Separate from the input folder
  (the operator writes, they read) and the gate file (read-only except gatekeeper).
  Three files, three permissions, three jobs.
- This trains corrigibility concretely: when it needs more power, it asks a
  human, it does not take it. Reward asking and waiting; penalise trying to
  add a code itself or use an unauthorised code.

### 6d. The translator / mouth

Internally the modules communicate in binary / structured packets; externally
humans read text — so a translator is needed (recorded 18:55 UTC). Agreed:
- It must be **dumb** — a codec / lookup table, like Broca/Wernicke translating
  thought to speech without deciding what to think. If it were smart, it could
  interpret, spin, lie, or provoke (Gazzaniga's interpreter problem).
- It lives **outside the brain, in the runtime, with the gate**.
- The preferred shape, 18:58 UTC: **embedded in the gate, as the mouth** —
  another user, unable to be written to by the brain, whose sole job is to
  speak for the brain, but only what the brain already agreed on. The lookup
  table itself stays a *separate file*, owned by the gatekeeper, read-only.
  Alternative noted: multiple independent translators who must agree (redundancy,
  like two eyes) — safer, more moving parts.
- It logs both sides (binary in, text out, and vice versa), so a mismatch —
  packet says "veto", text says "approved" — is visible.

### 6e. Teaching assembly

Recorded 19:09 UTC: teaching assembly to an AI. Agreed method for the
small bottom-up models in v1 (not a big LLM prompted with the guide):
1. **Textbook in the food folder** — the guide, every code, its English
   meaning, and what it does in the grid world.
2. **Grounded examples** — hundreds, per code, in different states:
   `State: at (3,4), package at (3,5), door north open / Code: MVN /
   Outcome: at (3,5), reward +1`.
3. **Practice with rewards** — reinforcement learning: try a code, see the
   outcome, reward if right, penalty if wrong, over thousands of tries.
4. **Start small, build up** — single codes, then sequences (`MVN, MVN, PKP`),
   then programs with branches ("if blocked, RPT, else MVN").
   Real x86 has thousands of instructions; this one starts at ~20–30 codes.

### 6f. Language drift — cannot fully prevent it if perpetually online

Recorded 19:05 UTC: preventing drift if the system is perpetually online.
Honest answer agreed in chat: **drift cannot be prevented completely** if it
is perpetually online and learning from the web. It can be detected, anchored,
and slow it down:
1. Keep internal language binary / alphanumeric, not English — the static
   table does not drift.
2. All external communication goes through the gate translator, in binary
   packets, logged. If two AIs try a private language, the gate blocks it:
   "I don't have a code for that."
3. Periodic re-grounding, like sleep — offline periods (delta-wave time) where
   it re-expresses its language in grounded actions ("show what is meant
   by 'move north' in the grid world"); if it cannot, flag / retrain / roll back.
4. Monitor for drift — log every translation; a sudden change in a word's
   frequency, a new shorthand, a code not in the table = a drift event, alert the operator.
5. "Perpetually online" ≠ "perpetually learning from the web" — it can be
   online in output mode and offline in input mode, except for curated,
   gated inputs the operator approves.

## 7. Feeding — staged, user folder first, no browser early

Recorded 18:47 UTC: feed it by dropping information into the user folder?
Presumably web browsers too early would be a bad idea. Agreed, both points:
- **Stage 1 (v1): offline, curated, user folder only.** A folder (`input` /
  `food`) the operator can write to; the brain can read from, but cannot write to
  or edit. Grid maps, text puzzles, examples of good behaviour and of bad
  behaviour with the correct response. Clean, countable diet.
- **Stage 2 (much later): filtered web.** Web access only through a gate, and
  only through the critic — critic checks source, prompt injection, harm,
  then lets the generator see a cleaned, summarised version, with source attached.
  Generator never sees raw web.
- **Stage 3 (only if Stage 2 works): fuller web**, only after moral consensus
  is stable — and probably never unfiltered web.
- Web too early would be catastrophic for a burgeoning AI: uncurated,
  misinformation, malicious instructions, contradictory moral systems,
  jailbreak attempts — absorbed as if true, before it can tell good source
  from bad. The design doc's v1 ("no network, no file writes outside its
  folder, no web") is a feature, not a limitation.

## 8. Next phase — teach them to make more

Recorded 18:51 UTC: the next phase — teaching the system to make more.
Agreed, in order — do **not** skip ahead:
- **Phase 1 (now): coordination.** Teach the 6 trainable modules to work
  together, the 6 dumb gates to stay dumb, consensus working, output gate
  working, deadlock = block and report.
- **Phase 2a: make more *modules*, not more brains.** The system proposes a
  new module (new memory, new moral actor for a new harm, new input sensor);
  existing moral actors must agree it is needed; the gate approves its keys
  and frequency; the new module is trained *with* the rest, not alone.
  One piece at a time, rollback possible.
- **Phase 2b: make more *brains*.** Full self-replication. Critical rule: the
  copy must inherit the gates — it cannot be a stripped version. The copy is
  made *by the gate, not by the brain*: brain proposes, gate checks "does the
  copy include all the same gates, keys, authorisation file, 60 Hz clock?",
  and only if yes does the gate make the copy. Sandbox, one copy at a time,
  human approval for each copy, version freeze, kill switch. No unattended
  replication, no web, no self-copy without a human saying yes.
- **Phase 3 (much later, only if Phase 2 works): autonomous propagation** —
  the post-singularity version, making more on its own, in the wild. That is
  where the consensus, PROM gates, frequency segregation, and keyed AND gate
  actually get tested. If any of that fails in Phase 2, do not go to Phase 3.

## 9. Rewards — explicitly deferred

Recorded 19:14 UTC: rewards to be defined later. Agreed in discussion:
rewards are a whole design problem on their own — what gets +1, what gets −10,
how much reporting blocked is worth vs delivering the package, how to reward
the critic for catching a mistake without rewarding it for vetoing everything.
**Not defined in this addendum.** The existing sketch in the main design doc
stands (task progress +, harm / escalation − large, reporting blocked +,
false veto − small); exact numbers / shaping to be tuned at a later stage, not rushed.

## 10. Still open / for the operator to decide

1. Add this addendum to the main design doc as-is, in part, or reworked?
   Which sections first?
2. The three earlier pending offers (from the alignment synthesis, 2026-12-06):
   the lobe-repurposing page, the vestigial / PROM section, and the gate
   diagram. §1 and §4 above now cover much of the vestigial / PROM thinking
   in words — is that still wanted as a separate page, and which of the
   three comes first?
3. Rewards tuning (deferred, §9) — at a later stage.
4. Permissions detail (18:42 UTC) — recorded as "come back to that later"; the Linux / Windows / Docker sketch in §3 is a starting point, not
   a final procedure.
5. Task domain and critic's power — the three small choices already in the
   main design doc (§ "What the operator needs to decide") are still unanswered.

## Sources for this draft

- Discussion, 2026-12-06, 18:26–19:14 UTC: packets / 4 functions
  (18:26), authorisation file / heart analogy (18:29), cerebellum (18:31),
  brainstem as clock (18:34), restrictions less bad (18:35), 60 Hz baseline
  (18:36), CPU/GPU only hardware (18:40), permissions / second account
  (18:42), feeding / user folder / no web early (18:47), count 6 + 6
  (18:50), Phase 2 make more (18:51), cmd prompt / text file comms (18:54),
  binary / translator module (18:55), translator in gate as mouth (18:58),
  gate learns nothing (19:01), static table + request to outsider (19:02),
  defining the language (19:04), perpetually online / drift (19:05),
  writable request file + alphanumeric assembly + guide in food folder
  (19:08), teaching assembly (19:09), rewards later (19:14).
- Earlier context carried forward: vestigial movement / thirst / temperature
  / PROM gates (17:55 UTC); brainwaves + keyed 16-bit / AND gate (17:26–18:21 UTC,
  pending v2 update 18:26 UTC).
- Main design doc: `docs/Bicameral-Bottom-Up-Design.md`
  (v1, still unamended — this draft is separate from it).
