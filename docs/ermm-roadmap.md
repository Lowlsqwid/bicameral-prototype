# ERMM Roadmap

Status key: DONE | CURRENT | NEXT | FUTURE

## DONE
- Python 3.12 + venv + PyTorch CUDA on the operator's machine
- v3 d_model 256, 4 layers/lobe, identity seed balanced dialogue diet
- Context-512 training, operator concept anchors, book pack dialogue expansion
- LM Studio diagnostic bridge: status daemon, evidence inbox/outbox, watcher summarises, operator verifies
- Held-out paraphrase eval, early-stopping A/B kept eval-only, multi-seed scoring
- Operator paraphrase variants, 35 pairs dictated by the operator

## CURRENT
- Stacked candidate e426caa2 current, multi-seed paraphrase mean 3.4/16
- Identity, waiting, tree, and time concepts routing; fear and dreams routing in wording the keyword scorer does not count
- Bridge watch mode live while the daemon runs

## NEXT
1. Variant round or scorer keywords for zero-hit concepts: maker, fun, wish, morning, sleep, dreams, unknown, fear
2. Milestone: icebreaker answers on-topic for two sentences, identity retained

## FUTURE
3. Tokenizer v4: byte-pair, 4k-8k vocab, fresh weights, step change
4. Lobe separation: left lobe judgement task, gate threshold blocks bad output
5. Memory retrieval: search history, prepend matches, sleep as consolidation
6. Scale within local GPU limits, data-bound not card-bound
