#!/usr/bin/env python3
"""Find a principle, its limits and its sources: python lookup.py "recovery undo" (or an ID such as INT-02).

Prints the three best matches. With no words it lists every title.
"""
import json
from pathlib import Path
import sys

ASSETS = Path(__file__).resolve().parent.parent / "assets"
WEIGHT = {"id": 9, "title": 5, "family": 3, "when": 3, "claim": 2, "action": 2, "avoid": 1, "boundary": 1}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    cards = json.loads((ASSETS / "principles.json").read_text(encoding="utf-8"))["principles"]
    sources = {s["id"]: s for s in json.loads((ASSETS / "sources.json").read_text(encoding="utf-8"))["sources"]}
    words = " ".join(sys.argv[1:]).lower().split()
    if not words:
        print("\n".join(f'{c["id"]}  {c["title"]}' for c in cards))
        return 0
    score = lambda c: sum(v for w in words for k, v in WEIGHT.items() if w in c[k].lower())
    found = [c for c in sorted(cards, key=score, reverse=True) if score(c)][:3]
    for c in found:
        print(f'{c["id"]}  {c["title"]} ({c["evidence_kind"]})')
        for key in ("claim", "when", "action", "avoid", "boundary", "test"):
            print(f"  {key}: {c[key]}")
        for s in c["sources"]:
            print(f'  source: {s}  {sources[s].get("title", "")}  {sources[s].get("url", "")}')
    if not found:
        print("No match. Run it without words to see every title.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
