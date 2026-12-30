"""Context-512 ERMM continuation experiment.

Dry run by default. Training only with --run.

Run from Documents\\ERMM on Sqwidcave:
    .\\.venv\\Scripts\\python.exe train_context512.py
    .\\.venv\\Scripts\\python.exe train_context512.py --run

One-variable change from baseline: same corpus_mixed2.txt, same identity
mix, training block/batch chars 256 -> 512, 10 epochs.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys

BASELINE_COPY = "sovereign_weights_v3_baseline_20261230.pt"
CORPUS = "corpus_mixed2.txt"
EPOCHS = 10
BATCH_CHARS = 512


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="ERMM context-512 continuation")
    parser.add_argument("--run", action="store_true", help="Actually train. Without this, dry run only.")
    parser.add_argument("--epochs", type=int, default=EPOCHS)
    args = parser.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    os.chdir(here)
    sys.path.insert(0, here)

    for name in ["sovereign_weights_v3.pt", CORPUS, "sovereign_core_v3.py"]:
        if not os.path.exists(name):
            print(f"Missing {name}; run from Documents\\ERMM.")
            return 2

    print(f"Weights: sovereign_weights_v3.pt sha256={sha256_file('sovereign_weights_v3.pt')}")
    print(f"Corpus: {CORPUS} bytes={os.path.getsize(CORPUS)}")
    print(f"Plan: epochs={args.epochs} batch_chars={BATCH_CHARS} corpus={CORPUS}")
    print(f"Baseline copy: {BASELINE_COPY}")

    if not args.run:
        print("Dry run only. No training, no weights changed. Re-run with --run to train.")
        return 0

    if not os.path.exists(BASELINE_COPY):
        shutil.copyfile("sovereign_weights_v3.pt", BASELINE_COPY)
        print(f"Baseline copied to {BASELINE_COPY} sha256={sha256_file(BASELINE_COPY)}")
    else:
        print(f"Baseline copy already exists: {BASELINE_COPY} sha256={sha256_file(BASELINE_COPY)}")

    import torch
    import sovereign_core_v3 as core

    core.model.load_state_dict(
        torch.load(core.WEIGHTS_PATH, map_location=core.DEVICE, weights_only=True)
    )
    print(f"Loaded {core.WEIGHTS_PATH} on {core.DEVICE}")
    core.enter_pseudo_sleep_consolidation_cycle(
        epochs=args.epochs,
        batch_chars=BATCH_CHARS,
        corpus_path=CORPUS,
    )
    print(f"Done. New weights sha256={sha256_file('sovereign_weights_v3.pt')}")
    print("Next: .\\.venv\\Scripts\\python.exe ermm_coherency_eval.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
