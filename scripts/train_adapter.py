#!/usr/bin/env python3
"""Validate pairs and print the official kit commands.

This project does not download or execute third party training code. The
operator supplies a reviewed participant kit checkout and foundation files.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit", type=Path, help="Reviewed participant kit checkout")
    args = parser.parse_args()
    rows = [json.loads(x) for x in (ROOT / "data/pairs.jsonl").read_text().splitlines()]
    missing = [i for i, r in enumerate(rows, 1) if not all(r.get(k) for k in ("prompt", "truth", "chosen", "rejected"))]
    if missing:
        raise SystemExit(f"Rows missing required fields: {missing[:10]}")
    print(f"Validated {len(rows)} preference pairs with references.")
    kit = str(args.kit) if args.kit else "/path/to/reviewed/telegraph-wasm-baseline"
    print("Run inside the reviewed kit checkout:")
    print(f"python -m float_runtime.train_adapter --intent ASSET_RESERVE_ATTESTATION --data {ROOT}/data/pairs.jsonl --check-data")
    print(f"python -m float_runtime.train_adapter --intent ASSET_RESERVE_ATTESTATION --data {ROOT}/data/pairs.jsonl --out runs/ASSET_RESERVE_ATTESTATION")
    print("python tools/minicheck/export_adapter.py --peft runs/ASSET_RESERVE_ATTESTATION/adapter --manifest foundation/foundation.json --class judgment --intent ASSET_RESERVE_ATTESTATION --max-tokens 512 --out runs/ASSET_RESERVE_ATTESTATION/ASSET_RESERVE_ATTESTATION.safetensors")
    print(f"Kit path supplied: {kit}")


if __name__ == "__main__":
    main()
