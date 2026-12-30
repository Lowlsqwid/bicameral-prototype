"""Multi-seed paraphrase check, mode B only.

Same 16 held-out prompts, keywords, temperature and top-k as
ermm_paraphrase_ab.py. Five seed offsets, the first reproducing the
original A/B run's B mode exactly. No history logging, no training.
"""

import hashlib
from datetime import datetime

from ermm_paraphrase_ab import BASE_SEED, PROMPTS, generate, keyword_hit

SEED_OFFSETS = [0, 1000, 2000, 3000, 4000]


def main() -> int:
    import torch
    import torch.nn.functional as functional
    import sovereign_core_v3 as core

    with open(core.WEIGHTS_PATH, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    core.model.load_state_dict(
        torch.load(core.WEIGHTS_PATH, map_location=core.DEVICE, weights_only=True)
    )

    print(f"Weights sha256={digest}")
    lines = [f"Weights sha256={digest}", "Mode B, five seed offsets", ""]
    concept_hits = {concept: 0 for concept, _, _ in PROMPTS}
    seed_totals = []
    for offset in SEED_OFFSETS:
        hits = 0
        chars = 0
        for index, (concept, prompt, keywords) in enumerate(PROMPTS):
            answer = generate(
                core, torch, functional, prompt, "B", BASE_SEED + offset + index
            )
            hit = keyword_hit(answer, keywords)
            hits += int(hit)
            chars += len(answer)
            concept_hits[concept] += int(hit)
            block = (
                f"[seed+{offset} {concept}] {prompt}\n{answer}\n"
                f"keyword_hit={hit} chars={len(answer)}\n"
            )
            print("\n" + block, end="")
            lines.append(block)
        seed_totals.append(hits)
        summary = (
            f"Seed offset {offset}: {hits}/{len(PROMPTS)} hits, "
            f"mean chars {chars / len(PROMPTS):.1f}"
        )
        print(summary)
        lines.append(summary)

    mean_hits = sum(seed_totals) / len(seed_totals)
    overall = (
        f"Per-seed hits: {seed_totals}  mean {mean_hits:.1f}/{len(PROMPTS)}  "
        f"range {min(seed_totals)}-{max(seed_totals)}"
    )
    print(overall)
    lines.append(overall)
    for concept, count in concept_hits.items():
        line = f"{concept}: {count}/{len(SEED_OFFSETS)} seeds hit"
        print(line)
        lines.append(line)

    name = f"ermm_paraphrase_multiseed_{datetime.now():%Y%m%d-%H%M}.txt"
    with open(name, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved {name}. Nothing logged to history, nothing trained.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
