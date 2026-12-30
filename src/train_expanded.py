"""Expanded corpus ERMM continuation.

Dry run builds corpus_mixed4.txt only. --run trains 5 epochs at 512.
Mix: corpus_mixed3 base plus corpus_dialogue3 repeated once, anchors and
identity already inside mixed3. Candidate anchor weights copied first.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys

BASE = "corpus_mixed3.txt"
DIALOGUE3 = "corpus_dialogue3.txt"
MIXED = "corpus_mixed4.txt"
ANCHOR_COPY = "sovereign_weights_v3_anchor_20261230.pt"
EPOCHS = 5
BATCH_CHARS = 512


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
    for name in ["sovereign_weights_v3.pt", BASE, DIALOGUE3, "sovereign_core_v3.py"]:
        if not os.path.exists(name):
            print(f"Missing {name}")
            return 2
    with open(BASE, encoding="utf-8", errors="ignore") as f:
        base = f.read()
    with open(DIALOGUE3, encoding="utf-8", errors="ignore") as f:
        dialogue = f.read()
    anchors = ""
    if os.path.exists("corpus_anchors_operator.txt"):
        with open("corpus_anchors_operator.txt", encoding="utf-8", errors="ignore") as f:
            anchors = f.read()
    anchor_repeats = 20
    mixed = base + "\n" + dialogue + "\n" + (anchors + "\n") * anchor_repeats
    with open(MIXED, "w", encoding="utf-8") as f:
        f.write(mixed)
    print(f"Weights sha256={sha256_file('sovereign_weights_v3.pt')}")
    print(f"Base chars={len(base)} dialogue3 chars={len(dialogue)} anchor repeats={anchor_repeats} mixed chars={len(mixed)}")
    print(f"Plan epochs={args.epochs} batch_chars={BATCH_CHARS}")
    if not args.run:
        print("Dry run only. Mixed corpus built, weights unchanged.")
        return 0
    if not os.path.exists(ANCHOR_COPY):
        shutil.copyfile("sovereign_weights_v3.pt", ANCHOR_COPY)
        print(f"Anchor candidate copied to {ANCHOR_COPY}")
    import torch
    import sovereign_core_v3 as core
    core.model.load_state_dict(torch.load(core.WEIGHTS_PATH, map_location=core.DEVICE, weights_only=True))
    core.enter_pseudo_sleep_consolidation_cycle(epochs=args.epochs, batch_chars=BATCH_CHARS, corpus_path=MIXED)
    print(f"Done. New weights sha256={sha256_file('sovereign_weights_v3.pt')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
