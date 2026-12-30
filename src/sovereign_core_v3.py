# sovereign_core_v3.py
# Minimal, testable scaffold for the custom bicameral model.
# Reuses: tokenizer, loop shape, memory log format, hardware probe, sleep idea.
# Fixes: positional encoding, dual lobes + cross-attention, sampling,
#        batched sleep with weight backup, one memory path, safe hardware read.
# NOT pushed to the GitHub repo. Design repo stays design-only until the operator says otherwise.
# Run on Windows after: Python 3.11/3.12, pip install torch (CUDA), torch.cuda.is_available() == True
import os
import json
import math
import shutil
import random
import datetime

import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
WEIGHTS_PATH = "sovereign_weights_v3.pt"
LOG_FILE = "sovereign_history.json"
# One memory path. Writer and reader must agree on this, unlike v3.8 / memory_logger.
MEMORY_PATH = LOG_FILE


# --- Tokenizer: kept from sovereign_core.py, 82 chars ---
class TokenizerEngine:
    def __init__(self):
        self.chars = " \nabcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?-:;()[]{}#_@'\""
        self.vocab_size = len(self.chars)
        self.char_to_idx = {ch: i for i, ch in enumerate(self.chars)}
        self.idx_to_char = {i: ch for i, ch in enumerate(self.chars)}

    def encode(self, text: str) -> torch.Tensor:
        indices = [self.char_to_idx.get(ch, 0) for ch in text]
        return torch.tensor(indices, dtype=torch.long, device=DEVICE).unsqueeze(0)

    def decode(self, tensor: torch.Tensor) -> str:
        indices = tensor.squeeze(0).tolist()
        return "".join([self.idx_to_char.get(idx, "?") for idx in indices])


# --- Positional encoding: the missing piece in v1. Gives the model a sense of order. ---
class PositionalEncoding(nn.Module):
    def __init__(self, d_model, max_len=512):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        pos = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(pos * div)
        pe[:, 1::2] = torch.cos(pos * div)
        self.register_buffer("pe", pe.unsqueeze(0))

    def forward(self, x):
        return x + self.pe[:, : x.size(1)]


def _lobe(d_model=256, nhead=8, num_layers=4):
    layer = nn.TransformerEncoderLayer(
        d_model=d_model, nhead=nhead, dim_feedforward=512, batch_first=True
    )
    return nn.TransformerEncoder(layer, num_layers=num_layers)


class BicameralModel(nn.Module):
    """Two small lobes, not one big transformer.
    RightLobeNet proposes (intuition / generator).
    LeftLobeNet audits (critic). Cross-attention is how they listen to each other.
    A dumb output head turns the combined state into next-character scores.
    """

    def __init__(self, vocab_size, d_model=256):
        super().__init__()
        self.d_model = d_model
        self.embedding = nn.Embedding(vocab_size, d_model)
        self.pos = PositionalEncoding(d_model)
        self.right_lobe = _lobe(d_model=d_model)
        self.left_lobe = _lobe(d_model=d_model)
        # Cross-attention bridge: right queries, left answers.
        self.bridge = nn.MultiheadAttention(d_model, num_heads=8, batch_first=True)
        self.fc_out = nn.Linear(d_model, vocab_size)

    def forward(self, src):
        x = self.pos(self.embedding(src))
        # Causal mask: position i may only see positions <= i.
        # Without this the model reads the next character it must predict.
        seq = src.size(1)
        mask = torch.triu(
            torch.full((seq, seq), float("-inf"), device=src.device), diagonal=1
        )
        right = self.right_lobe(x, mask=mask)
        left = self.left_lobe(x, mask=mask)
        # Bridge: combine, so neither lobe decides alone.
        bridged, _ = self.bridge(right, left, left, attn_mask=mask)
        combined = right + bridged
        return self.fc_out(combined)


tokenizer = TokenizerEngine()
model = BicameralModel(vocab_size=tokenizer.vocab_size).to(DEVICE)
optimizer = optim.AdamW(model.parameters(), lr=0.001)
criterion = nn.CrossEntropyLoss()


# --- Hardware probe: kept from file1.py, fixed so it never crashes the program ---
def read_hardware():
    """Return {'Used VRAM (MB)': ..., 'GPU Temperature': ...} or None if unavailable.
    Runs only when called, never on import. No thresholds are enforced here;
    reporting only. A gate, not this function, decides what to do with the numbers.
    """
    try:
        import pynvml

        pynvml.nvmlInit()
        try:
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            return {
                "Used VRAM (MB)": round(mem.used / (1024 * 1024), 2),
                "GPU Temperature": round(float(temp), 2),
            }
        finally:
            pynvml.nvmlShutdown()
    except Exception:
        return None


# --- Generation: sampling, not greedy argmax ---
def generate_text_response(prompt_text: str, max_gen_length=150, temperature=0.7, top_k=10) -> str:
    model.eval()
    # Match dialogue corpus format so the model answers instead of continuing.
    wrapped = f"Prompt: {prompt_text}\nResponse:"
    input_tokens = tokenizer.encode(wrapped)
    generated = input_tokens.clone()
    with torch.no_grad():
        for step in range(max_gen_length):
            outputs = model(generated[:, -512:])
            logits = outputs[:, -1, :] / max(temperature, 0.1)
            # Newline is high-probability in book text; forbid it early so
            # answers run to a full sentence instead of stopping at once.
            if step < 40:
                logits[:, tokenizer.char_to_idx.get("\n", 1)] = float("-inf")
            # Top-k sampling: keep the k most likely characters, roll a weighted dice.
            top_vals, top_idx = torch.topk(logits, k=min(top_k, logits.size(-1)))
            probs = F.softmax(top_vals, dim=-1)
            choice = torch.multinomial(probs, num_samples=1)
            next_token = top_idx.gather(-1, choice)
            generated = torch.cat((generated, next_token), dim=1)
            if next_token.item() == tokenizer.char_to_idx.get("\n", 1):
                break
    return tokenizer.decode(generated[:, input_tokens.size(1):]).strip()


# --- Memory: one file, one format, used by both generate and sleep ---
def log_conversation_cycle(prompt: str, response: str):
    history = []
    if os.path.exists(MEMORY_PATH):
        try:
            with open(MEMORY_PATH, "r", encoding="utf-8") as f:
                history = json.load(f)
        except Exception:
            history = []
    history.append(
        {"timestamp": str(datetime.datetime.now()), "prompt": prompt, "response": response}
    )
    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=4)


def load_history():
    if not os.path.exists(MEMORY_PATH):
        return []
    try:
        with open(MEMORY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


# --- Sleep: batched, with a held-out check and a backup before overwriting weights ---
def enter_pseudo_sleep_consolidation_cycle(epochs=5, batch_chars=256, corpus_path=None):
    if corpus_path:
        if not os.path.exists(corpus_path):
            print(f"[SLEEP]: No such file: {corpus_path}")
            return
        with open(corpus_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        print(f"[SLEEP]: Training on {corpus_path}, {len(text)} chars.")
    else:
        history = load_history()
        if len(history) < 2:
            print("[SLEEP]: Not enough history yet. Talk to the model first.")
            return
        text = ""
        for entry in history[-10:]:
            text += f"Prompt: {entry.get('prompt', '')} Response: {entry.get('response', '')}\n"
    if len(text) < 50:
        print("[SLEEP]: Text too short to train on.")
        return
    # Batch must fit inside the training split, or zero batches run.
    batch_chars = min(batch_chars, max(32, int(len(text) * 0.9) - 2))

    # Shuffle training blocks before splitting, so held-out text is a
    # fair sample of the whole corpus, not just its tail. Block size
    # matches batch_chars so Prompt/Response pairs stay intact longer
    # when training at 512 chars.
    blocks = [text[i:i + batch_chars] for i in range(0, len(text), batch_chars)]
    random.Random(42).shuffle(blocks)
    shuffled = "".join(blocks)
    tokens = tokenizer.encode(shuffled).squeeze(0)
    split = int(len(tokens) * 0.9)
    train_tokens, val_tokens = tokens[:split], tokens[split:]

    # Batch 32 sequences per step. Batch-1 training launches thousands of
    # tiny kernels and pins GPU 3D usage in spikes; batched steps are
    # fewer, larger, and far smoother on the card.
    seq_batch = 32

    def make_batches(tokens, shuffle):
        starts = list(range(0, len(tokens) - batch_chars, batch_chars))
        if shuffle:
            random.shuffle(starts)
        for i in range(0, len(starts), seq_batch):
            group = starts[i : i + seq_batch]
            yield torch.stack([tokens[s : s + batch_chars] for s in group])

    model.train()
    best_val = None
    best_state = None
    stale_epochs = 0
    for epoch in range(epochs):
        total_loss = 0.0
        batches = 0
        for chunk in make_batches(train_tokens, shuffle=True):
            inputs, targets = chunk[:, :-1], chunk[:, 1:]
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs.reshape(-1, tokenizer.vocab_size), targets.reshape(-1))
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            batches += 1
        # Held-out check.
        with torch.no_grad():
            model.eval()
            v_losses = []
            for chunk in make_batches(val_tokens, shuffle=False):
                v_in, v_tar = chunk[:, :-1], chunk[:, 1:]
                v_losses.append(
                    criterion(model(v_in).reshape(-1, tokenizer.vocab_size), v_tar.reshape(-1)).item()
                )
            val_loss = sum(v_losses) / max(len(v_losses), 1)
            model.train()
        print(f"[SLEEP] epoch {epoch + 1}/{epochs} train loss {total_loss / max(batches, 1):.4f} val loss {val_loss:.4f}")
        if best_val is None or val_loss < best_val:
            best_val = val_loss
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            stale_epochs = 0
        else:
            stale_epochs += 1
            if stale_epochs >= 5:
                print("[SLEEP]: Held-out loss stale 5 epochs, stopping early.")
                break
    if best_state is not None:
        model.load_state_dict(best_state)
        print(f"[SLEEP]: Restored best weights, val loss {best_val:.4f}")

    # Backup before overwriting. Never mutate weights without a way back.
    if os.path.exists(WEIGHTS_PATH):
        shutil.copyfile(WEIGHTS_PATH, WEIGHTS_PATH + ".bak")
    torch.save(model.state_dict(), WEIGHTS_PATH)
    print(f"[SLEEP]: Weights saved to {WEIGHTS_PATH}")


if __name__ == "__main__":
    if os.path.exists(WEIGHTS_PATH):
        print(f"Loading weights from {WEIGHTS_PATH}...")
        # weights_only=True: do not execute arbitrary code from a weights file.
        model.load_state_dict(torch.load(WEIGHTS_PATH, map_location=DEVICE, weights_only=True))
    else:
        print("Fresh random weights. Talk first, sleep later.")
        torch.save(model.state_dict(), WEIGHTS_PATH)

    print("=== SOVEREIGN AI WORKSTATION v3 (d_model 256, 4 layers per lobe) ===")
    print("Commands: exit | sleep | train <file> | train_all | anything else = prompt")
    hw = read_hardware()
    if hw:
        print(f"Hardware: {hw}")

    while True:
        user_input = input("\nEnter prompt: ")
        cmd = user_input.strip().lower()
        if cmd == "exit":
            break
        if cmd == "sleep":
            enter_pseudo_sleep_consolidation_cycle()
            continue
        if cmd == "train_all":
            parts = []
            for name in ["corpus_pride.txt", "corpus_holmes.txt",
                         "corpus_frankenstein.txt", "corpus_alice.txt",
                         "corpus_dracula.txt", "corpus_jane_eyre.txt",
                         "corpus_treasure_island.txt", "corpus_time_machine.txt",
                         "corpus_heart_of_darkness.txt", "corpus_great_expectations.txt",
                         "corpus_dialogue2.txt",
                         "corpus_ethan.txt", "corpus_ethan.txt"]:
                if os.path.exists(name):
                    with open(name, encoding="utf-8", errors="ignore") as f:
                        parts.append(f.read())
                    print(f"[SLEEP]: Added {name}")
            combined = "\n".join(parts)
            with open("corpus_combined.txt", "w", encoding="utf-8") as f:
                f.write(combined)
            enter_pseudo_sleep_consolidation_cycle(epochs=60, corpus_path="corpus_combined.txt")
            continue
        if cmd.startswith("train "):
            enter_pseudo_sleep_consolidation_cycle(epochs=60, corpus_path=user_input.strip()[6:].strip())
            continue
        if user_input.strip():
            output = generate_text_response(user_input)
            print(f"\n[OUTPUT]:\n{output}")
            log_conversation_cycle(user_input, output)
