"""Paraphrase generalisation eval. No history logging, no training."""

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


def main() -> int:
    import torch
    import sovereign_core_v3 as core
    core.model.load_state_dict(torch.load(core.WEIGHTS_PATH, map_location=core.DEVICE, weights_only=True))
    torch.manual_seed(20261230)
    lines = []
    hits = 0
    for concept, prompt, keywords in PROMPTS:
        answer = core.generate_text_response(prompt).strip()
        low = answer.lower()
        hit = any(re.search(r"\b" + re.escape(k) + r"\b", low) for k in keywords)
        hits += int(hit)
        print(f"\n[{concept}] {prompt}\n{answer}\nkeyword_hit={hit} chars={len(answer)}")
        lines.append(f"[{concept}] {prompt}\n{answer}\nkeyword_hit={hit} chars={len(answer)}\n")
    print(f"\nKeyword hits: {hits}/{len(PROMPTS)}")
    lines.append(f"Keyword hits: {hits}/{len(PROMPTS)}\n")
    name = f"ermm_paraphrase_{datetime.now():%Y%m%d-%H%M}.txt"
    with open(name, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved {name}. Nothing logged to history, nothing trained.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
