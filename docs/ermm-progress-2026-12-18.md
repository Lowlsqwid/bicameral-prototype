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

## Later on 2026-12-18: v3, dialogue diet, identity seed

- Training became batched (32 sequences per step, shuffled), with patience
  early-stop and best-weight restore. Generation forbids newline for the
  first 40 characters and wraps prompts in Prompt/Response format.
- Book corpus sequence (Pride and Prejudice, Sherlock Holmes,
  Frankenstein, Alice) then operator corpus: val loss 1.88, down from
  2.17 before the books.
- v3 (`src/sovereign_core_v3.py`): d_model 256, 4 layers per lobe,
  8 heads, separate weights file. Combined corpus training
  (`train_all`, four books plus operator corpus twice, 2,134,700 chars)
  reached val loss 1.2490. Train/validation split shuffles 256-char
  blocks before dividing, after a tail-split flaw was caught.
- Dialogue corpus extracted from quoted speech in the books, reshaped
  into Prompt/Response pairs: v1 3,698 pairs, val 0.9989.
- Book pack 2 added (Dracula, Jane Eyre, Treasure Island, The Time
  Machine, Heart of Darkness, Great Expectations). Dialogue v2 across
  ten books: 10,094 pairs. Combined corpus 7,287,133 chars,
  val loss 1.2140.
- Identity seed (`docs/identity-seed.txt`, operator-approved) at 100
  percent of diet collapsed all answers to seed lines; at 1.4 percent
  it vanished; at 6.8 percent mixed into dialogue v2 it held:
  "Who are you?" answers "I am ERMM, a small model learning to speak."
  while other questions keep the dialogue voice. Mixed val loss 0.9398.
- Icebreaker questions (`docs/icebreakers.txt`) used as prompt set.
- Corpus files and weights remain local; only code, seed, prompts and
  this record are pushed.
