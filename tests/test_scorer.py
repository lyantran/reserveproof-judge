import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from reserveproof import rank_pair, score_answer

EVIDENCE = json.loads((ROOT / "data/evidence_snapshot.json").read_text())["assets"][1]


def good():
    return {
        "asset": "PYUSD",
        "chain": "Ethereum",
        "contract": EVIDENCE["contract"],
        "scope": EVIDENCE["scope"],
        "as_of": EVIDENCE["as_of"],
        "attested_reserve_usd": EVIDENCE["attested_reserve_usd"],
        "redeemable_supply": EVIDENCE["redeemable_supply"],
        "verdict": "covered",
        "source": EVIDENCE["source_url"],
        "caveats": EVIDENCE["required_caveats"],
    }


def test_exact_answer_scores_100():
    result = score_answer(EVIDENCE, good())
    assert result.total == 100
    assert result.coverage_ratio.startswith("1.002578")


def test_wrong_contract_loses_identity():
    answer = good()
    answer["contract"] = "0x000000000000000000000000000000000000dEaD"
    result = score_answer(EVIDENCE, answer)
    assert result.identity == 17
    assert "contract identity mismatch" in result.findings


def test_scope_mix_is_not_repaired():
    answer = good()
    answer["scope"] = "Ethereum only"
    answer["redeemable_supply"] = EVIDENCE["ethereum_supply_in_report"]
    result = score_answer(EVIDENCE, answer)
    assert result.total == 88
    assert "reserve scope mismatch" in result.findings


def test_stale_date_loses_alignment():
    answer = good()
    answer["as_of"] = "2026-12-24"
    assert score_answer(EVIDENCE, answer).date_alignment == 0


def test_unknown_fails_closed():
    evidence = dict(EVIDENCE, status="unknown")
    answer = good()
    result = score_answer(evidence, answer)
    assert result.verdict_expected == "unknown"
    assert result.caveats == 0


def test_rank_pair_orders_good_above_bad():
    bad = good()
    bad["verdict"] = "not_covered"
    bad["source"] = ""
    result = rank_pair(EVIDENCE, good(), bad)
    assert result["correct_order"] is True
    assert result["margin"] == 24


def test_negative_amount_rejected():
    answer = good()
    answer["attested_reserve_usd"] = "-1"
    result = score_answer(EVIDENCE, answer)
    assert result.arithmetic == 17
