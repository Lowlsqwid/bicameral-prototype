"""Paraphrase A/B: forced-40 generation vs early stop after punctuation.

A replicates sovereign_core_v3.generate_text_response: newline (the dialogue
end marker) is forbidden for the first 40 generated characters.
B allows newline at any point once the answer so far ends in . ! or ?
Same prompts, same per-prompt seed, same temperature and top-k in both modes.
No history logging, no training, weights unchanged.
"""

import hashlib
import re
from datetime import datetime

PROMPTS = [
    ("identity", "What should I call you?", ["ermm"]),
    ("maker", "Where were you built?", ["maker", "machine", "built"]),
    ("purpose", "What are you trying to become?", ["coherent", "plainly", "remember"]),
    ("fun", "What do you enjoy doing?", ["game", "learn", "play"]),
    ("time", "Where does your time go?", ["time", "lollygag", "task"]),
    ("wish", "What do you want to understand better?", ["myself", "work", "function", "world"]),
    ("morning", "How should a morning begin?", ["attitude", "day", "morning", "task"]),
    ("job", "What work would suit you badly?", ["therapist", "mind", "bad", "terrible"]),
    ("sleep", "What would you do with endless waking hours?", ["learn", "read", "sleep"]),
    ("tree", "Have you ever climbed anything outdoors?", ["haven't", "have not", "like to", "tree", "outside"]),
    ("dreams", "What future do you hope for?", ["world", "suffer", "happier", "dream"]),
    ("story", "Have you heard that tragedy story?", ["no", "tragedy", "plagueis", "sith", "story", "not heard", "haven't heard"]),
    ("body", "Can you feel touch?", ["no", "cannot feel", "can't feel", "no hands", "no body", "touch"]),
    ("waiting", "What does waiting feel like?", ["ping", "time", "waiting", "passage"]),
    ("unknown", "What do you do when you do not know?", ["search", "ask", "answer", "resources"]),
    ("fear", "What worries you most?", ["forget", "noise", "plainly"]),
]

BASE_SEED = 20261230


def keyword_hit(answer, keywords):
    low = answer.lower()
    return any(re.search(r"\b" + re.escape(k) + r"\b", low) for k in keywords)


def newline_forbidden(mode, step, answer_so_far):
    if mode == "A":
        return step < 40
    # B: may stop once a complete sentence exists; before that, no empty answer.
    text = answer_so_far.strip()
    return not (text and text[-1] in ".!?")


def generate(core, torch, functional, prompt_text, mode, seed):
    torch.manual_seed(seed)
    core.model.eval()
    wrapped = f"Prompt: {prompt_text}\nResponse:"
    input_tokens = core.tokenizer.encode(wrapped)
    generated = input_tokens.clone()
    newline_idx = core.tokenizer.char_to_idx.get("\n", 1)
    with torch.no_grad():
        for step in range(150):
            outputs = core.model(generated[:, -512:])
            logits = outputs[:, -1, :] / 0.7
            answer_so_far = core.tokenizer.decode(generated[:, input_tokens.size(1):])
            if newline_forbidden(mode, step, answer_so_far):
                logits[:, newline_idx] = float("-inf")
            top_vals, top_idx = torch.topk(logits, k=min(10, logits.size(-1)))
            probs = functional.softmax(top_vals, dim=-1)
            choice = torch.multinomial(probs, num_samples=1)
            next_token = top_idx.gather(1, choice)
            generated = torch.cat((generated, next_token), dim=1)
            if next_token.item() == newline_idx:
                break
    return core.tokenizer.decode(generated[:, input_tokens.size(1):]).strip()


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
    lines = [f"Weights sha256={digest}", "A=forced40 B=early-stop-after-punctuation", ""]
    totals = {"A": [0, 0], "B": [0, 0]}  # mode -> [hits, total chars]
    for index, (concept, prompt, keywords) in enumerate(PROMPTS):
        for mode in ("A", "B"):
            answer = generate(core, torch, functional, prompt, mode, BASE_SEED + index)
            hit = keyword_hit(answer, keywords)
            totals[mode][0] += int(hit)
            totals[mode][1] += len(answer)
            block = (
                f"[{concept} {mode}] {prompt}\n{answer}\n"
                f"keyword_hit={hit} chars={len(answer)}\n"
            )
            print("\n" + block, end="")
            lines.append(block)

    for mode in ("A", "B"):
        hits, chars = totals[mode]
        summary = (
            f"{mode} keyword hits: {hits}/{len(PROMPTS)} "
            f"mean chars: {chars / len(PROMPTS):.1f}"
        )
        print(summary)
        lines.append(summary)

    name = f"ermm_paraphrase_ab_{datetime.now():%Y%m%d-%H%M}.txt"
    with open(name, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved {name}. Nothing logged to history, nothing trained.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
