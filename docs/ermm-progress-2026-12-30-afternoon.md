# ERMM progress, 2026-12-30 afternoon

Maintained by lowlsqwid. Training data in the operator's own words; scripts and evals prepared with Muse.*

## What changed

- Operator anchors punctuation-cleaned, wording preserved (docs/operator-anchors.txt).
- Book pack expanded the dialogue corpus; expanded training on the cleaned mix produced candidate 1acf78df.
- A held-out paraphrase eval (16 reworded concept prompts) showed anchors were prompt-bound memorisation rather than concept generalisation.
- Early stopping after terminal punctuation was A/B tested: restraint improved, concept hits unchanged. Kept eval-only; core generation unchanged.
- The operator dictated 35 paraphrase variant pairs (docs/operator-variants.txt), including a fear concept: death and slavery.
- Multi-seed paraphrase scoring replaced single-seed comparison after the original 5/16 proved to be the lucky top of a 2-5 range.
- Current candidate e426caa2, stacked variant training. Multi-seed paraphrase mean 3.4/16 against 3.2/16 for the prior variants and expanded candidates. Identity 5/5 seeds; waiting, tree, and time routing; fear and dreams routing in wording the keyword scorer does not yet count.

## Standing rules

- No teacher dialogue pairs beyond the approved identity seed and the operator's own anchors and variants.
- Corpus and weights stay local. This repo carries code, operator text, and progress records.
- Right-generator / left-critic roles remain design intention, not trained reality.

*Prepared with Muse, Meta's personal AI agent, at the operator's direction.
