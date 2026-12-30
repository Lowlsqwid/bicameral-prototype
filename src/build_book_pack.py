"""Build ERMM public-domain book pack and dialogue extraction.

Dry run lists titles. --download fetches plain text from Project Gutenberg
through Gutendex metadata, strips Gutenberg header/footer, extracts quoted
dialogue exchanges with quality filters, writes corpus_dialogue3.txt.

No teacher-generated dialogue. Public-domain text only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import urllib.parse
import urllib.request

GUTENBERG_IDS = {
    "Adventures of Huckleberry Finn": 76,
    "The Adventures of Tom Sawyer": 74,
    "Little Women": 514,
    "Anne of Green Gables": 45,
    "The Wonderful Wizard of Oz": 55,
    "Through the Looking-Glass": 12,
    "The Adventures of Sherlock Holmes": 1661,
    "The Jungle Book": 236,
    "Just So Stories": 2781,
    "A Christmas Carol": 46,
    "The Prince and the Pauper": 1837,
    "Kidnapped": 421,
    "Emma": 158,
    "Sense and Sensibility": 161,
    "Northanger Abbey": 121,
    "The War of the Worlds": 36,
    "The Invisible Man": 5230,
    "The Strange Case of Dr. Jekyll and Mr. Hyde": 43,
    "The Picture of Dorian Gray": 174,
    "The Scarlet Pimpernel": 163,
}

TITLES = [
    "Adventures of Huckleberry Finn",
    "The Adventures of Tom Sawyer",
    "Little Women",
    "Anne of Green Gables",
    "The Wonderful Wizard of Oz",
    "Through the Looking-Glass",
    "The Adventures of Sherlock Holmes",
    "The Jungle Book",
    "Just So Stories",
    "A Christmas Carol",
    "The Prince and the Pauper",
    "Kidnapped",
    "Emma",
    "Sense and Sensibility",
    "Northanger Abbey",
    "The War of the Worlds",
    "The Invisible Man",
    "The Strange Case of Dr. Jekyll and Mr. Hyde",
    "The Picture of Dorian Gray",
    "The Scarlet Pimpernel",
]

ARCHAIC = re.compile(r"\b(thou|thee|thy|thine|hath|doth|ere|whence|hither|thither)\b", re.I)
QUOTE = re.compile(r"[“\"]([^“”\"]{8,260})[”\"]")


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")


def fetch_bytes(url: str) -> bytes:
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ERMM corpus builder"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except Exception as e:
            last = e
    raise last


def fetch_json(url: str) -> dict:
    return json.loads(fetch_bytes(url).decode("utf-8"))


def fetch_text(url: str) -> str:
    return fetch_bytes(url).decode("utf-8", errors="ignore")


def gutenberg_text(title: str) -> tuple[str, str]:
    book_id = GUTENBERG_IDS.get(title)
    if book_id:
        for url in [
            f"https://www.gutenberg.org/files/{book_id}/{book_id}-0.txt",
            f"https://www.gutenberg.org/files/{book_id}/{book_id}.txt",
            f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt",
        ]:
            try:
                return fetch_text(url), url
            except Exception:
                continue
    q = urllib.parse.quote(title)
    data = fetch_json(f"https://gutendex.com/books/?search={q}")
    for book in data.get("results", []):
        formats = book.get("formats", {})
        for key, url in formats.items():
            if key.startswith("text/plain") and not url.endswith(".zip"):
                return fetch_text(url), url
    raise RuntimeError(f"No plain text found for {title}")


def strip_gutenberg(text: str) -> str:
    start = re.search(r"\*\*\* START OF.*?\*\*\*", text, re.S)
    end = re.search(r"\*\*\* END OF.*?\*\*\*", text, re.S)
    if start:
        text = text[start.end():]
    if end:
        text = text[:end.start()]
    return text


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def good_pair(prompt: str, response: str) -> bool:
    if not (12 <= len(prompt) <= 220 and 20 <= len(response) <= 220):
        return False
    if "?" not in prompt and not re.search(r"\b(you|your|tell|say|ask)\b", prompt, re.I):
        return False
    if prompt.count("!") + response.count("!") > 1:
        return False
    if ARCHAIC.search(prompt) or ARCHAIC.search(response):
        return False
    if re.search(r"chapter|contents|illustration", prompt + response, re.I):
        return False
    return response[-1] in ".?!"


def extract_pairs(text: str) -> list[tuple[str, str]]:
    quotes = [clean(q) for q in QUOTE.findall(text)]
    pairs = []
    seen = set()
    for a, b in zip(quotes, quotes[1:]):
        if good_pair(a, b):
            key = (a.lower(), b.lower())
            if key not in seen:
                seen.add(key)
                pairs.append((a, b))
    return pairs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="Download books and build corpus_dialogue3.txt")
    parser.add_argument("--out-dir", default="book_pack")
    args = parser.parse_args()

    print(f"Titles: {len(TITLES)}")
    for t in TITLES:
        print(f"- {t}")
    if not args.download:
        print("Dry run only. Re-run with --download.")
        return 0

    os.makedirs(args.out_dir, exist_ok=True)
    all_pairs: list[tuple[str, str]] = []
    manifest = []
    for title in TITLES:
        try:
            raw, url = gutenberg_text(title)
        except Exception as e:
            print(f"SKIP {title}: {e}")
            continue
        text = strip_gutenberg(raw)
        path = os.path.join(args.out_dir, f"corpus_{slug(title)}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        pairs = extract_pairs(text)
        all_pairs.extend(pairs)
        manifest.append({"title": title, "url": url, "chars": len(text), "pairs": len(pairs), "path": path})
        print(f"{title}: chars={len(text)} pairs={len(pairs)}")

    with open("corpus_dialogue3.txt", "w", encoding="utf-8") as f:
        for prompt, response in all_pairs:
            f.write(f"Prompt: {prompt}\nResponse: {response}\n")
    with open(os.path.join(args.out_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"Total pairs: {len(all_pairs)}")
    print("Wrote corpus_dialogue3.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
