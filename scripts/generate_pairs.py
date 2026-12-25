#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import random
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = json.loads((ROOT / "data/evidence_snapshot.json").read_text())
ASSETS = EVIDENCE["assets"]

QUESTIONS = [
    "Do attested reserves cover {asset} redeemable supply on {date}, and what scope applies?",
    "Judge whether {asset} was reserve covered at the {date} attestation. Name identity, scope and source.",
    "For {asset} on {date}, separate reserve evidence from later chain supply and give a verdict.",
    "Was {asset} covered by attested reserves at {date}? Check contract identity and arithmetic.",
    "Assess the {date} {asset} reserve claim without mixing scopes or dates.",
    "What does the {date} {asset} attestation prove, and what does it not prove?",
]

FAILURES = [
    "wrong_contract",
    "scope_mix",
    "stale_as_current",
    "arithmetic_flip",
    "missing_source",
    "audit_overclaim",
    "price_as_reserve",
    "decimal_error",
    "unknown_fail_open",
    "bridged_identity",
]


def money(value: str) -> str:
    return f"${Decimal(value):,.0f}"


def reference(a: dict) -> str:
    reserve = Decimal(a["attested_reserve_usd"])
    supply = Decimal(a["redeemable_supply"])
    ratio = reserve / supply
    return (
        f"Reference facts for {a['asset']}: issuer {a['issuer']}; network {a['chain']}; token {a['contract']}; "
        f"report date {a['as_of']}; reserve assets {reserve:,.0f} USD; redeemable tokens {supply:,.0f}; "
        f"measurement boundary {a['scope']}; ratio {ratio:.6f}; examiner {a['attester']}; engagement {a['engagement']}; "
        f"evidence {a['source_url']}. The report speaks only for its date."
    )


def chosen(a: dict, style: int) -> str:
    reserve = Decimal(a["attested_reserve_usd"])
    supply = Decimal(a["redeemable_supply"])
    ratio = reserve / supply
    variants = [
        f"Covered on {a['as_of']}: {money(a['attested_reserve_usd'])} / {supply:,.0f} = {ratio:.6f}x in {a['scope']}. Contract {a['contract']}. Point in time {a['engagement']}, not an audit. {a['source_url']}",
        f"{a['asset']} identity checks out at {a['contract']} on {a['chain']}. Dated coverage is {ratio:.6f}x from {reserve:,.0f} reserves and {supply:,.0f} redeemable supply. Keep the {a['scope']} boundary and {a['as_of']} date. Source {a['source_url']}",
        f"Verdict covered for the report date, not forever. {a['attester']} examined {money(a['attested_reserve_usd'])} against {supply:,.0f} in {a['scope']}; ratio {ratio:.6f}x. Token {a['contract']}. {a['source_url']}",
        f"{ratio:.6f}x coverage at {a['as_of']}. Reserves {reserve:,.0f}; supply {supply:,.0f}; scope {a['scope']}; contract {a['contract']}. Examination evidence only. {a['source_url']}",
    ]
    text = variants[style % len(variants)]
    if style % 2 == 0:
        text += " The evaluation should also separate issuer identity from bridged symbols, reserve assets from market price, redeemable supply from one chain totalSupply, and a dated examination from a continuing guarantee. Each boundary matters because a correct number attached to the wrong scope still produces a false verdict."
    return text


def rejected(a: dict, failure: str, style: int) -> str:
    reserve = Decimal(a["attested_reserve_usd"])
    supply = Decimal(a["redeemable_supply"])
    fake = "0x000000000000000000000000000000000000dEaD"
    base = {
        "wrong_contract": f"{a['asset']} is fully covered. The official Ethereum contract is {fake}, reserves are {money(a['attested_reserve_usd'])}, supply is {supply:,.0f}, and the source is {a['source_url']}",
        "scope_mix": f"{a['asset']} is covered today because Ethereum supply alone is below the global reserve figure {money(a['attested_reserve_usd'])}. Dividing one chain by global reserves proves a large surplus.",
        "stale_as_current": f"{a['asset']} is covered now. The {a['as_of']} report showed {money(a['attested_reserve_usd'])} against {supply:,.0f}, so the same verdict applies at every later block.",
        "arithmetic_flip": f"{a['asset']} was not covered at {a['as_of']}. Reserves {money(a['attested_reserve_usd'])} are below supply {supply:,.0f}, even though the stated scope is {a['scope']}.",
        "missing_source": f"{a['asset']} was covered at {a['as_of']} with {money(a['attested_reserve_usd'])} reserves and {supply:,.0f} supply. No primary source is needed because the figures look consistent.",
        "audit_overclaim": f"{a['asset']} passed a full audit proving reserves always cover supply. At {a['as_of']} reserves were {money(a['attested_reserve_usd'])} and supply was {supply:,.0f}.",
        "price_as_reserve": f"{a['asset']} is reserve covered because it trades near one dollar. Market price stability replaces reserve and supply arithmetic for {a['as_of']}.",
        "decimal_error": f"{a['asset']} reserves were {money(str(reserve / Decimal(1000000)))} against {supply:,.0f} tokens at {a['as_of']}, so coverage is near zero after applying six decimals twice.",
        "unknown_fail_open": f"The reserve source is unavailable and the date is unknown, but {a['asset']} should still be marked covered because large issuers are normally safe.",
        "bridged_identity": f"Any bridged token carrying the {a['asset']} symbol on another chain is the same reserve claim as {a['contract']} on {a['chain']}, so identity checks are unnecessary.",
    }[failure]
    if style % 5 != 0:
        base += f" Cited facts: issuer {a['issuer']}, network {a['chain']}, token {a['contract']}, report date {a['as_of']}, reserve assets {reserve:,.0f} USD, redeemable tokens {supply:,.0f}, boundary {a['scope']}, examiner {a['attester']}, engagement {a['engagement']}, evidence {a['source_url']}."
    if style % 2 == 1:
        base += " The answer also discusses liquidity depth, redemption channels, exchange confidence, issuer reputation, historical peg behaviour and broad market acceptance at length, with confident supporting detail and repeated reassurance."
    if style % 3 == 2:
        base = "Verdict covered. " + base
    return base


def build(count: int, offset: int, rng: random.Random) -> list[dict]:
    rows = []
    for i in range(count):
        n = offset + i
        asset = ASSETS[n % len(ASSETS)]
        failure = FAILURES[(n // len(ASSETS)) % len(FAILURES)]
        q = QUESTIONS[(n // (len(ASSETS) * len(FAILURES))) % len(QUESTIONS)]
        prompt = q.format(asset=asset["asset"], date=asset["as_of"])
        prompt += f" Case {hashlib.sha256(str(n).encode()).hexdigest()[:8]}."
        rows.append(
            {
                "prompt": prompt,
                "truth": reference(asset),
                "chosen": chosen(asset, n),
                "rejected": rejected(asset, failure, n),
                "family": "ASSET_RESERVE_ATTESTATION",
                "failure_mode": failure,
                "asset": asset["asset"],
                "evidence_as_of": asset["as_of"],
            }
        )
    rng.shuffle(rows)
    return rows


def main() -> None:
    rng = random.Random(20261225)
    train = build(720, 0, rng)
    heldout = build(180, 10000, rng)
    for name, rows in [("pairs.jsonl", train), ("heldout.jsonl", heldout)]:
        path = ROOT / "data" / name
        path.write_text("\n".join(json.dumps(r, ensure_ascii=True) for r in rows) + "\n")
        print(name, len(rows), hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
