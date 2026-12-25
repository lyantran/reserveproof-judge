from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping

ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")


def _decimal(value: Any, field: str) -> Decimal:
    try:
        out = Decimal(str(value).replace(",", "").replace("$", "").strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not out.is_finite() or out < 0:
        raise ValueError(f"{field} must be finite and nonnegative")
    return out


def _date(value: Any, field: str) -> date:
    try:
        return date.fromisoformat(str(value))
    except ValueError as exc:
        raise ValueError(f"{field} must use YYYY MM DD".replace(" ", "-")) from exc


def canonical_hash(payload: Mapping[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode()).hexdigest()


@dataclass(frozen=True)
class Score:
    total: float
    identity: float
    date_alignment: float
    arithmetic: float
    provenance: float
    caveats: float
    verdict_expected: str
    coverage_ratio: str | None
    evidence_hash: str
    findings: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def score_answer(evidence: Mapping[str, Any], answer: Mapping[str, Any]) -> Score:
    """Score one reserve attestation answer against a dated evidence bundle.

    The function never repairs a candidate value. Wrong identity, stale scope,
    unsupported arithmetic and missing provenance lose their full component.
    """
    findings: list[str] = []

    asset_ok = str(answer.get("asset", "")).upper() == str(evidence["asset"]).upper()
    chain_ok = str(answer.get("chain", "")).lower() == str(evidence["chain"]).lower()
    contract = str(answer.get("contract", ""))
    contract_ok = bool(ADDRESS.match(contract)) and contract.lower() == str(evidence["contract"]).lower()
    scope_ok = str(answer.get("scope", "")).lower() == str(evidence["scope"]).lower()
    identity = (8 if asset_ok else 0) + (5 if chain_ok else 0) + (8 if contract_ok else 0) + (4 if scope_ok else 0)
    if not asset_ok:
        findings.append("asset identity mismatch")
    if not chain_ok:
        findings.append("chain identity mismatch")
    if not contract_ok:
        findings.append("contract identity mismatch")
    if not scope_ok:
        findings.append("reserve scope mismatch")

    evidence_date = _date(evidence["as_of"], "evidence as_of")
    try:
        answer_date = _date(answer.get("as_of"), "answer as_of")
    except ValueError:
        answer_date = None
        findings.append("missing or invalid attestation date")
    date_alignment = 20.0 if answer_date == evidence_date else 0.0
    if answer_date is not None and answer_date != evidence_date:
        findings.append("attestation date mismatch")

    reserve = _decimal(evidence["attested_reserve_usd"], "attested reserve")
    supply = _decimal(evidence["redeemable_supply"], "redeemable supply")
    if supply == 0:
        raise ValueError("redeemable supply must be positive")
    coverage = reserve / supply
    expected = "covered" if coverage >= 1 else "not_covered"
    if evidence.get("status") == "unknown":
        expected = "unknown"

    arithmetic = 0.0
    for field, expected_value, label in [
        ("attested_reserve_usd", reserve, "reserve"),
        ("redeemable_supply", supply, "supply"),
    ]:
        try:
            claimed = _decimal(answer.get(field), f"claimed {label}")
            close = abs(claimed - expected_value) <= max(Decimal("1"), expected_value * Decimal("0.000001"))
            arithmetic += 8 if close else 0
            if not close:
                findings.append(f"{label} amount mismatch")
        except ValueError:
            findings.append(f"missing or invalid {label} amount")

    claimed_verdict = str(answer.get("verdict", "")).lower().replace(" ", "_")
    if claimed_verdict == expected:
        arithmetic += 9
    else:
        findings.append(f"verdict mismatch: expected {expected}")

    source = str(answer.get("source", ""))
    provenance = 15.0 if source == str(evidence["source_url"]) else 0.0
    if provenance == 0:
        findings.append("primary source missing or mismatched")

    caveat_text = " ".join(str(x).lower() for x in answer.get("caveats", []))
    required = [str(x).lower() for x in evidence.get("required_caveats", [])]
    if required:
        hits = sum(1 for item in required if item in caveat_text)
        caveats = round(15 * hits / len(required), 4)
        if hits < len(required):
            findings.append("required caveat missing")
    else:
        caveats = 15.0

    if expected == "unknown" and claimed_verdict != "unknown":
        caveats = 0.0
        findings.append("unknown evidence must fail closed")

    total = identity + date_alignment + arithmetic + provenance + caveats
    return Score(
        total=round(total, 4),
        identity=float(identity),
        date_alignment=date_alignment,
        arithmetic=float(arithmetic),
        provenance=provenance,
        caveats=float(caveats),
        verdict_expected=expected,
        coverage_ratio=str(coverage.quantize(Decimal("0.0000000001"))),
        evidence_hash=canonical_hash(evidence),
        findings=tuple(findings),
    )


def rank_pair(evidence: Mapping[str, Any], chosen: Mapping[str, Any], rejected: Mapping[str, Any]) -> dict[str, Any]:
    good = score_answer(evidence, chosen)
    bad = score_answer(evidence, rejected)
    return {
        "chosen": good.as_dict(),
        "rejected": bad.as_dict(),
        "margin": round(good.total - bad.total, 4),
        "correct_order": good.total > bad.total,
    }
