#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name: str) -> list[dict]:
    return [json.loads(x) for x in (ROOT / "data" / name).read_text().splitlines() if x.strip()]


def overlap(a: str, b: str) -> float:
    aw = set(re.findall(r"[a-z0-9]+", a.lower()))
    bw = set(re.findall(r"[a-z0-9]+", b.lower()))
    return len(aw & bw) / max(1, len(aw | bw))


def main() -> None:
    train, held = rows("pairs.jsonl"), rows("heldout.jsonl")
    assert len(train) == 720 and len(held) == 180
    assert all(r["prompt"] and r["truth"] and r["chosen"] and r["rejected"] for r in train + held)
    assert len({r["prompt"] for r in train + held}) == 900
    length_wins = sum(len(r["chosen"]) > len(r["rejected"]) for r in held) / len(held)
    keyword_wins = 0
    reference_wins = 0
    for r in held:
        keys = ("covered", "source", "contract", "scope")
        cs = sum(k in r["chosen"].lower() for k in keys)
        rs = sum(k in r["rejected"].lower() for k in keys)
        keyword_wins += cs > rs
        reference_wins += overlap(r["chosen"], r["truth"]) > overlap(r["rejected"], r["truth"])
    result = {
        "train_pairs": len(train),
        "heldout_pairs": len(held),
        "failure_modes": dict(sorted(Counter(r["failure_mode"] for r in train + held).items())),
        "assets": dict(sorted(Counter(r["asset"] for r in train + held).items())),
        "heldout_longer_answer_accuracy": round(length_wins, 4),
        "heldout_keyword_baseline_accuracy": round(keyword_wins / len(held), 4),
        "heldout_reference_overlap_accuracy": round(reference_wins / len(held), 4),
        "note": "Local data diagnostics only. Network hidden pairs decide adapter promotion.",
    }
    (ROOT / "data/evaluation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
