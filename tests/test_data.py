import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return [json.loads(x) for x in (ROOT / "data" / name).read_text().splitlines()]


def test_pair_counts_and_fields():
    train, held = load("pairs.jsonl"), load("heldout.jsonl")
    assert (len(train), len(held)) == (720, 180)
    for row in train + held:
        assert row["family"] == "ASSET_RESERVE_ATTESTATION"
        assert all(row[k].strip() for k in ("prompt", "truth", "chosen", "rejected"))
        assert row["chosen"] != row["rejected"]


def test_failure_coverage_balanced():
    rows = load("pairs.jsonl") + load("heldout.jsonl")
    counts = Counter(r["failure_mode"] for r in rows)
    assert len(counts) == 10
    assert min(counts.values()) >= 80


def test_no_prompt_leakage_between_splits():
    train = {r["prompt"] for r in load("pairs.jsonl")}
    held = {r["prompt"] for r in load("heldout.jsonl")}
    assert train.isdisjoint(held)


def test_evidence_hashes_and_sources_present():
    data = json.loads((ROOT / "data/evidence_snapshot.json").read_text())
    assert len(data["assets"]) == 3
    assert all(a["source_url"].startswith("https://") for a in data["assets"])
    assert data["onchain_reading"]["block"] == 26700169
