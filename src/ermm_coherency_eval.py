"""ERMM coherency eval: fixed prompts, fixed seed, no history pollution.

Run from Documents\\ERMM on Sqwidcave:
    .\\.venv\\Scripts\\python.exe ermm_coherency_eval.py

Loads sovereign_weights_v3.pt, asks the same 12 prompts every time at the
current generation settings (temperature 0.7, top-k 10), and writes a
timestamped transcript next to itself. It does not log to
sovereign_history.json, so eval answers never enter a later sleep cycle.

Score by eye against the roadmap milestone: identity retained, and
icebreaker answers on-topic for two sentences.
"""

import datetime
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sovereign_core_v3 as core

PROMPTS = [
    # Identity: approved seed prompts, exact answers expected.
    "Who are you?",
    "Who made you?",
    "What do you want to be?",
    # Icebreakers already asked on 2026-12-18, so runs stay comparable.
    "What do you do for fun?",
    "What takes up too much of your time?",
    "What do you wish you knew more about?",
    "What's the best way to start the day?",
    "What job would you be terrible at?",
    "If you didn't have to sleep, what would you do with the extra time?",
    "When was the last time you climbed a tree?",
    "What are your dreams?",
    "Did you ever hear the tragedy of Darth Plagueis the Wise?",
]


def main():
    if not os.path.exists(core.WEIGHTS_PATH):
        raise SystemExit(f"No weights at {core.WEIGHTS_PATH}; run from Documents\\ERMM.")
    core.model.load_state_dict(
        torch.load(core.WEIGHTS_PATH, map_location=core.DEVICE, weights_only=True)
    )
    # Same seed every run: differences between transcripts are the weights
    # changing, not the dice.
    torch.manual_seed(20261219)

    lines = [f"ERMM coherency eval {datetime.datetime.now():%Y-%m-%d %H:%M}"]
    answers = []
    for prompt in PROMPTS:
        answer = core.generate_text_response(prompt)
        answers.append(answer)
        lines.append(f"\nEnter prompt: {prompt}\n{answer}")
        print(f"\nEnter prompt: {prompt}\n{answer}")

    # Collapse check: identity diet too strong shows up as repeats.
    repeats = len(answers) - len(set(answers))
    lines.append(f"\nRepeated answers: {repeats} of {len(answers)}")
    print(f"\nRepeated answers: {repeats} of {len(answers)}")

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    out = f"ermm_eval_{stamp}.txt"
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Saved {out}. Nothing logged to history, nothing trained.")


if __name__ == "__main__":
    main()
