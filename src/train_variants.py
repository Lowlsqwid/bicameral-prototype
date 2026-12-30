"""Paraphrase-variant ERMM continuation.

Dry run builds corpus_mixed5.txt only. --run trains at 512.
Mix: corpus_mixed4 base plus operator paraphrase variants repeated.
Current weights copied to a prevariants backup before training.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys

BASE = "corpus_mixed4.txt"
VARIANTS = "corpus_variants_operator.txt"
MIXED = "corpus_mixed5.txt"
BACKUP = "sovereign_weights_v3_prevariants_20261230.pt"
EPOCHS = 5
BATCH_CHARS = 512
VARIANT_REPEATS = 25


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--epochs", type=int, default=EPOCHS)
    args = parser.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    os.chdir(here)
    sys.path.insert(0, here)
    for name in ["sovereign_weights_v3.pt", BASE, VARIANTS, "sovereign_core_v3.py"]:
        if not os.path.exists(name):
            print(f"Missing {name}")
            return 2
    with open(BASE, encoding="utf-8", errors="ignore") as f:
        base = f.read()
    with open(VARIANTS, encoding="utf-8", errors="ignore") as f:
        variants = f.read()
    mixed = base + "\n" + (variants + "\n") * VARIANT_REPEATS
    with open(MIXED, "w", encoding="utf-8") as f:
        f.write(mixed)
    share = 100.0 * len(variants) * VARIANT_REPEATS / len(mixed)
    print(f"Weights sha256={sha256_file('sovereign_weights_v3.pt')}")
    print(f"Base chars={len(base)} variant chars={len(variants)} repeats={VARIANT_REPEATS} share={share:.2f}% mixed chars={len(mixed)}")
    print(f"Plan epochs={args.epochs} batch_chars={BATCH_CHARS}")
    if not args.run:
        print("Dry run only. Mixed corpus built, weights unchanged.")
        return 0
    if not os.path.exists(BACKUP):
        shutil.copyfile("sovereign_weights_v3.pt", BACKUP)
        print(f"Current weights copied to {BACKUP}")
    import torch
    import sovereign_core_v3 as core
    core.model.load_state_dict(torch.load(core.WEIGHTS_PATH, map_location=core.DEVICE, weights_only=True))
    core.enter_pseudo_sleep_consolidation_cycle(epochs=args.epochs, batch_chars=BATCH_CHARS, corpus_path=MIXED)
    print(f"Done. New weights sha256={sha256_file('sovereign_weights_v3.pt')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
