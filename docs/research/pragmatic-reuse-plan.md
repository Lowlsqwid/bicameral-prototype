# Pragmatic reuse plan — from the old Python to the new custom model

Attribution: vibe-coded with two AI models. The prior ERMM build (sovereign_mind.py v1.0-v3.8, memory_logger.py, file1.py, sovereign_core.py) and its after-action review were built with Gemini. This plan and the v2 scaffold were built with Muse, based on that Gemini work and on a full read-back of the prior code. The operator directed, reviewed, and decided what to keep as-is for prototyping.

Plain-language version. Goal: a small custom PyTorch bicameral network, built from scratch, that actually learns, instead of two prompted LLMs pretending to be two brains.

## What the old code was, in one line each

- `sovereign_mind.py` v3.8: two LLMs in LM Studio talking to each other. Right Brain (Hermes) invents, Left Brain (Llama) criticises. It worked as a demo, but it was roleplay, not a brain.
- `memory_logger.py`: saves a compressed summary of each conversation to a log file.
- `file1.py`: reads the operator's GPU temperature and VRAM use.
- `sovereign_core.py`: a first custom PyTorch model. One transformer, character-level, with a sleep function that retrains it on old conversations.

## The 30% that was probably unclear

- **Positional encoding:** a transformer on its own has no sense of order. "dog bites man" and "man bites dog" look the same to it. Positional encoding is just a page number stamped on each token, so the model can tell what came first.
- **Cross-attention bridge:** the two lobes need a way to listen to each other. Cross-attention lets the Right lobe's output look at the Left lobe's output (and vice versa) before deciding. That is the corpus callosum, in code.
- **Greedy vs sampling:** the old generator always picked the single most likely next character. That is deterministic and repetitive. Sampling rolls a weighted dice instead, so output varies but still favours likely characters. Temperature controls how wild that dice is.
- **Sleep overfitting:** the old sleep trained 50 times on the same single chunk of text. That is cramming one page 50 times. It memorises that page and forgets everything else. The fix is to train in small batches, hold some text back to check against, and stop if the check gets worse.
- **Gate:** not a smart model. A dumb rule outside the brain: if X, block. Deadlock means block and report. No single part of the brain can approve its own output or rewrite its own file.

## What to keep, what to drop, what to fix

Keep:
- The loop shape: generate, critique, defend, synthesise.
- The memory log format: timestamp, goal, insights, strategy, telemetry.
- The hardware probe: VRAM + temperature, as a function, not as top-level code that runs on import.
- The tokenizer: 82 characters, encode/decode.
- The sleep idea: retrain on old conversations, save weights.

Drop:
- LM Studio, the OpenAI client, the two 8B models, all system prompts, all temperatures as a mechanism.
- Token-counting metrics (Volatility / Friction / Rebellion Threshold). Replace with real outcome metrics: loss, veto rate, divergence.
- Regex code extraction and self-overwriting. Any file write goes through the operator, not through model output.

Fix before trusting it:
- One memory path, writer and reader agree on it.
- Positional encoding, always.
- Backup weights before sleep overwrites them. Load with `weights_only=True`.
- Hardware read must return None on failure, never crash the program.
- Generation must sample, not always argmax.

## Pragmatic order — smallest testable step first

1. **Environment (30 minutes, on the operator's Windows machine):** install Python 3.11 or 3.12, disable the Windows Store `python` alias, `pip install torch --index-url https://download.pytorch.org/whl/cu121`, then run `python -c "import torch; print(torch.cuda.is_available())"`. If that prints True, the operator is unblocked. Nothing else matters until this does.
2. **Tiny dual-lobe model (the scaffold in this folder):** `sovereign_core_v2_pragmatic.py`. Two small lobes, positional encoding, cross-attention, sampling generation, batched sleep with a backup. Train it on a few hundred lines of text on CPU first, just to prove the loop works. If it learns order and generates varied text, the architecture is sound.
3. **Memory + hardware wired in:** one log file, one load function, hardware probe called once per turn, with a threshold that only reports, it does not decide anything yet.
4. **Gate, last:** a separate dumb check before any file write or weight save. Consensus of the two lobes, deadlock = block and report. Do this after the model works, not before, or the operator will be debugging the gate and the model at the same time.

## What is included here

- `sovereign_core_v2_pragmatic.py` — a minimal scaffold implementing steps 2-3 above. It is not a finished AI, it is a testable starting point. Syntax-checked only (no torch on the machine that wrote it), so run step 1 first, then run it on the operator's machine.
- This plan file. This scaffold is research only. It is not built or run as part of this repo, and src/ stays empty by design.
