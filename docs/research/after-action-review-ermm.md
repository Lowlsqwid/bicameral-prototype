# After-action review: prior execution, sovereign_mind.py v1.0 through v3.8

Research note, not code. No executable code from the prior build is included in this repo, and the design prototype in this repo remains design only. This note records what a separate local build, run by the operator on a Windows workstation, actually did, so the design here can learn from it instead of repeating it.

Scope: an off-grid, multi-model orchestration loop (`sovereign_mind.py` v1.0 through v3.8) on an NVIDIA GeForce RTX 4070 Ti Super (16 GB VRAM), using two local 8B models (`hermes-2-pro-llama-3-8b` and `meta-llama-3-8b-instruct`) through LM Studio. The later work pivoted from that prompt-based loop toward a custom PyTorch bicameral network built from scratch. The prototype described here is referred to below as ERMM, its local project name. It is a separate build from the design in this repo.

## Executive summary

The prototype proved that two local 8B models can debate, audit code, monitor live GPU telemetry, and manage a compressed dual-memory pipeline. Testing also exposed the hard limits of prompt-based orchestration, driving the pivot toward building a custom, self-modifying PyTorch Bicameral Neural Network from scratch.

## What worked

- Adversarial dual-model specialization: splitting roles worked well. At high temperature (1.1), the Right Brain acted as an organic code generator and creative explorer, while the Left Brain (0.2-0.3) acted as a strict engineering auditor that caught edge cases, added try/except blocks, and enforced type safety.
- Intent intercept firewall: gating code execution behind explicit lowercase string triggers ("compile" and "write code") eliminated unprompted code generation in normal conversation.
- Dual-memory architecture: separating memory into a raw short-term turn buffer (`short_term_buffer.txt`) and a compressed long-term JSON archive (`memory_logger.py` -> `bicameral_archive.log`) reduced context bloat, preserving context for active inference.
- Live hardware telemetry (pynvml): after correcting hallucinated API methods, the models compiled a working hardware sensor (`file1.py`) that read live VRAM usage (15,855.11 MB) and core temperature (47 C) directly from the GPU drivers.

## Friction points and architectural limits

- Pretrained weight constraints: no matter how strict the system prompts were, pretrained models reverted to baked-in training habits, such as formatting conversational answers inside markdown code blocks or inventing plausible-sounding lore when memory context was sparse.
- State and parsing fragility: relying on regex markdown extraction (`re.findall`) and string-matched file headers caused occasional file-routing collisions, single-line string flattening (`str(code_blocks)`), and indexing bugs (`choices` vs `choices[0]`).
- The "pseudo-sleep" ceiling: prompt engineering cannot alter a model's underlying neural weights. Achieving true offline memory consolidation in the Hope sense (see `citations.md`, Behrouz et al. 2025, 2026) requires native backpropagation over custom tensor weights.
- Environment blockers: running on a Python 3.14 pre-release environment prevented pip from finding pre-compiled PyTorch CUDA wheels, and a Windows App Execution Alias intercepted the shorthand `python` command.

## Recommended next steps for migration

1. Resolve the Python runtime: install Python 3.11 or 3.12 (with "Add to PATH" enabled) or disable the Windows Store app alias so PyTorch CUDA wheels install cleanly.
2. Verify CUDA handshake: confirm `torch.cuda.is_available()` returns True on the RTX 4070 Ti Super before running custom neural scripts.
3. Evolve `sovereign_core.py` into a true bicameral network: expand the single-transformer starter (`sovereign_core.py`) into the planned dual-lobe PyTorch architecture (RightLobeNet + LeftLobeNet + Cross-Attention Bridge) wired directly to the pynvml hardware monitor and the sleep backpropagation loop.

## Reconciliation against the code as read back

The following corrections were made when the code files were read back in full, and they qualify two claims above. They are kept here so a reader does not take the after-action review at face value.

- The context reduction figure in the original review (74-98%) is the text compression ratio from `memory_logger.py`, not a measured VRAM saving. The field in that code is named `vram_savings_ratio_pct`, but it measures how much debate text was cut, not how much VRAM was freed.
- The intent firewall claim is overstated. Gating on "compile" / "write code" does stop code generation in normal conversation, but `compile_generated_code` in v3.8 could still overwrite `sovereign_mind.py` itself if the model output contained that header, with only a `.bak` backup as protection. That self-mutation path is why the brakes decision followed v3.8: a gate outside the network, consensus of moral actors, deadlock meaning block and report.
- The VRAM reading, 15,855.11 MB, is near-full for a 16 GB card, consistent with two 8B models loaded in LM Studio, not a light load.
- Two further issues found on read-back, kept as-is for prototyping: `memory_logger.py` writes to a drive-relative Windows path (`os.path.join('C:', 'Users', ...)`), which is not the absolute path intended, and that path does not match the read path in `sovereign_mind.py`, so long-term recall may read a different file than the logger writes. In `sovereign_core.py`, the TransformerEncoder has no positional encoding, generation is greedy argmax with no sampling, and the sleep cycle runs 50 epochs on a single flattened sequence, which overfits that sequence rather than consolidating broadly.

## Lessons for this design

- Prompted LLMs roleplay a bicameral mind; they do not become one. The right brain spoke for both in the first experiment. Separation has to be structural: separate weights or processes, a narrow fixed channel, no shared free chat.
- Identity leaks without a hard boundary. The prior build needed an identity guard and output stripping because the models kept writing each other's headings. The guard belongs outside the brain, in the gate and the packet format.
- Memory is the communication system. Short-term raw memory worked; long-term compression dropped everything non-technical (top 3 sentences containing technical keywords only), and writer and reader disagreed on the path. Test the round trip, and preserve decisions and outcomes, not just keyword sentences.
- Metrics must measure outcomes, not word counts. The prior AffectiveFilter counted intuitive and logical tokens; its TF-IDF function was never used. Measure veto rate, override rate, divergence, and blocked reports instead.
- Self-mutation without a gate is the core failure mode. A model output parsed by regex must never be able to rewrite its own master file. That is what the gate, the separate gatekeeper account, consensus, and deadlock-means-block are for.
- The custom model needs positional encoding, sampling in generation, batched training with a held-out check, and safe weight loading (`weights_only`) before any sleep cycle is trusted to mutate weights.
