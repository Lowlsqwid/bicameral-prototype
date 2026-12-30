"""Operator concept-anchor ERMM continuation.

Dry run by default. Training only with --run.
Builds corpus_mixed3.txt from corpus_mixed2.txt plus operator anchors
repeated to about 3 percent of total corpus, trains 5 epochs at 512.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys

BASE_CORPUS = "corpus_mixed2.txt"
ANCHORS = "corpus_anchors_operator.txt"
MIXED = "corpus_mixed3.txt"
CANDIDATE1_COPY = "sovereign_weights_v3_candidate1_20261230.pt"
EPOCHS = 5
BATCH_CHARS = 512
TARGET_SHARE = 0.03


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_mixed() -> tuple[int, int, float]:
    with open(BASE_CORPUS, encoding="utf-8", errors="ignore") as f:
        base = f.read()
    with open(ANCHORS, encoding="utf-8") as f:
        anchors = f.read().strip() + "\n"
    repeats = max(1, round((TARGET_SHARE * len(base)) / max(len(anchors), 1)))
    mixed = base + "\n" + anchors * repeats
    with open(MIXED, "w", encoding="utf-8") as f:
        f.write(mixed)
    share = (len(anchors) * repeats) / len(mixed)
    return repeats, len(mixed), share


def main() -> int:
    parser = argparse.ArgumentParser(description="ERMM operator anchor continuation")
    parser.add_argument("--run", action="store_true", help="Actually train. Without this, dry run only.")
    parser.add_argument("--epochs", type=int, default=EPOCHS)
    args = parser.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    os.chdir(here)
    sys.path.insert(0, here)

    for name in ["sovereign_weights_v3.pt", BASE_CORPUS, ANCHORS, "sovereign_core_v3.py"]:
        if not os.path.exists(name):
            print(f"Missing {name}; run from Documents\\ERMM.")
            return 2

    repeats, mixed_len, share = build_mixed()
    print(f"Weights sha256={sha256_file('sovereign_weights_v3.pt')}")
    print(f"Anchors bytes={os.path.getsize(ANCHORS)} repeats={repeats} share={share:.2%}")
    print(f"Mixed corpus {MIXED} chars={mixed_len}")
    print(f"Plan epochs={args.epochs} batch_chars={BATCH_CHARS}")

    if not args.run:
        print("Dry run only. Mixed corpus built, no training, weights unchanged.")
        return 0

    if not os.path.exists(CANDIDATE1_COPY):
        shutil.copyfile("sovereign_weights_v3.pt", CANDIDATE1_COPY)
        print(f"Candidate1 copied to {CANDIDATE1_COPY}")
    else:
        print(f"Candidate1 copy exists: {CANDIDATE1_COPY}")

    import torch
    import sovereign_core_v3 as core

    core.model.load_state_dict(torch.load(core.WEIGHTS_PATH, map_location=core.DEVICE, weights_only=True))
    core.enter_pseudo_sleep_consolidation_cycle(epochs=args.epochs, batch_chars=BATCH_CHARS, corpus_path=MIXED)
    print(f"Done. New weights sha256={sha256_file('sovereign_weights_v3.pt')}")
    print("Next: .\\.venv\\Scripts\\python.exe ermm_coherency_eval.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
