# ERMM progress, 2026-12-18

First working run of the sovereign scaffold on the operator's Windows
machine (RTX 4070 Ti Super 16 GB), under Python 3.12 with PyTorch CUDA 12.4.

## What runs

`src/sovereign_core_v2_pragmatic.py` - two small lobes (RightLobeNet
intuition, LeftLobeNet auditing, d_model 128, 2 layers each) with a
cross-attention bridge, 82-character tokenizer, positional encoding,
sampling generation, pseudo-sleep consolidation with held-out check and
weight backup, pynvml hardware probe. No pretrained weights, no external
APIs. Commands: `exit`, `sleep`, `train <file>`, anything else is a prompt.

Install torch from the CUDA index explicitly; the default PyPI wheel is
CPU-only:

    pip install torch --index-url https://download.pytorch.org/whl/cu124
    pip install -r requirements.txt

## Results

- Fresh weights: uniform character soup, as expected.
- Seed corpus (4.6 KB): val loss 4.39 to 2.69.
- Operator corpus (101 KB of the operator's own writing, not in this
  repo): val loss 2.59 to 2.17 over 17 epochs, early stop on held-out
  turn. Output moved from soup to English-shaped fragments.

## Bugs found and fixed during the run

- Sleep batch larger than the history text ran zero training batches.
  Batch size now shrinks to fit.
- Validation fed the whole held-out split at once, past the 512-token
  positional limit. Validation now chunks; generation uses the last
  512 tokens.
- No causal mask: each position could see the next character it had to
  predict, val loss collapsed to 0.02 by copying the answer. Causal
  mask added to both lobes and the bridge; leaked weights discarded
  and the model retrained. Honest val loss is 2.17.

## Next

Larger corpus, then a larger model (d_model 256, more layers).
Weights and corpora stay local; this repo carries code and notes.

Attribution: scaffold and fixes drafted by Muse (Meta) under the
operator's direction, from the operator's sovereign_core and AAR.
