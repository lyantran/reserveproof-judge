# ReserveProof Judge

ReserveProof Judge is a Telegraph evaluator adapter package for the `ASSET_RESERVE_ATTESTATION` family in Mission 02 Stablecoin. It teaches the shared MiniCheck foundation to reward answers that align token identity, chain, contract, reserve scope, report date, arithmetic and primary provenance. It penalises confident answers that mix one chain supply with global reserves, carry an old examination into a later block, treat market price as reserve evidence, or call an examination an audit.

![ReserveProof Judge](docs/banner.svg)

## Why this is distinctive

Most reserve answers fail by attaching a correct number to the wrong boundary. This package makes boundary alignment the central measurement. A candidate can cite every figure correctly and still lose when the conclusion uses Ethereum supply against global reserves. A short answer can beat a long answer when its identity, date, scope and arithmetic are exact. Unknown evidence must fail closed.

The package contains an auditable companion scorer. The scorer is not a comparator module and is not submitted as node code. It exists so reviewers can reproduce the rubric, inspect failure cases and verify that the preference data follows the same rules.

## Official fit

Season II Part 2 runs from 17 December 2026 to 1 January 2027 at 23:59 UTC. Evaluator Adapters has three awards of 250 USD in the current official rules. An adapter must be compatible and versioned, with repeatable tests, valid reference evidence, integrity safeguards and a fair baseline comparison or credible new coverage. Measurement validity must reach 28 of 40 and the full entry must reach 70 of 100.

`ASSET_RESERVE_ATTESTATION` is a judgment family. Telegraph therefore accepts a LoRA delta package for the shared foundation. Deterministic families take no adapter. Registration belongs on the family name, not on `ASSET_RESERVE_ATTESTATION_GENERAL`.

Official sources:

* Campaign and rules: https://anjoman.ai/dashboard/hackathon/season-2/part-2/rules
* Mission 02 Stablecoin: https://github.com/telegraphprotocol/bounties/issues/190
* Intent catalogue: https://github.com/telegraphprotocol/bounties/blob/main/docs/INTENTS.md
* Adapter guide: https://anjoman.ai/docs/scoring/build-a-scoring-module
* Training guide: https://anjoman.ai/docs/scoring/train-a-scoring-adapter

## Evidence

`data/evidence_snapshot.json` contains dated public evidence for USDC, PYUSD and USDT. Each bundle preserves issuer, chain, contract, scope, report date, reserve amount, redeemable supply, attester, engagement type and source. It also records a public PYUSD Ethereum totalSupply reading at block 26700169 on 24 December 2026. That reading is deliberately marked as unsafe for direct comparison with the September global reserve report.

Important scope notes:

* USDC and PYUSD figures use global redeemable supply at 30 September 2026.
* USDT figures use group liabilities at 30 September 2026.
* Examination evidence is point in time evidence. It is not an audit and does not prove coverage at a later date.
* A bridged symbol is not the same identity as the native contract named in the evidence.

## Dataset

The generator creates 720 training pairs and 180 held out pairs. Every row contains `prompt`, `truth`, `chosen` and `rejected`, matching the official trainer format. Assets are balanced across USDC, PYUSD and USDT. Ten failure modes are balanced across the full set:

1. Wrong contract
2. Scope mix
3. Stale report used as current proof
4. Arithmetic verdict flip
5. Missing primary source
6. Examination overstated as audit
7. Market price used as reserve proof
8. Decimal error
9. Unknown evidence failed open
10. Bridged identity accepted as native identity

Rejected answers often contain the correct cited facts while drawing the wrong conclusion. This prevents the adapter from learning that copying numbers or repeating keywords is enough.

Local held out diagnostics:

| Baseline | Accuracy |
| --- | ---: |
| Longer answer | 0.5000 |
| Keyword count | 0.5667 |
| Reference overlap | 0.2000 |

These are data quality diagnostics, not a claim of network performance. Telegraph hidden pairs decide promotion. The adapter must beat the incumbent or foundation score by at least two pairs in the official competition.

## Quick start

```bash
python3 scripts/generate_pairs.py
python3 scripts/evaluate.py
python3 scripts/train_adapter.py
python3 -m pytest -q
```

Open `demo/index.html` in a browser for the static interactive audit demo. No account, API key, wallet or network call is required for the local package.

## Train and export

Use a reviewed checkout of the official participant kit and the current foundation files. The local helper validates every pair and prints the exact commands:

```bash
python3 scripts/train_adapter.py --kit /path/to/reviewed/telegraph-wasm-baseline
```

Training target:

* Family: `ASSET_RESERVE_ATTESTATION`
* Class: `judgment`
* Format: `lora-v2` safetensors delta
* Rank: 8
* Alpha: 16
* Target modules: query and value attention
* Maximum tokens: 512
* Foundation identity: `ec915083f2861de46875bfafee1a9c93070d81d71a91cb22689a4adb4705b726`

After export, validate and smoke score the actual package with the official kit, host the immutable safetensors file at an HTTPS or IPFS address, serve the runnable endpoint behind public HTTPS, and register the Keccak 256 hash through the supported Anjoman flow. Registration, bond, fee address and wallet signing require the entrant account and explicit approval.

## Companion scorer

```python
import json
import sys
sys.path.insert(0, "src")
from reserveproof import score_answer

evidence = json.load(open("data/evidence_snapshot.json"))["assets"][1]
answer = {
    "asset": "PYUSD",
    "chain": "Ethereum",
    "contract": evidence["contract"],
    "scope": evidence["scope"],
    "as_of": evidence["as_of"],
    "attested_reserve_usd": evidence["attested_reserve_usd"],
    "redeemable_supply": evidence["redeemable_supply"],
    "verdict": "covered",
    "source": evidence["source_url"],
    "caveats": evidence["required_caveats"],
}
print(score_answer(evidence, answer).as_dict())
```

Score components total 100: identity 25, date alignment 20, arithmetic 25, provenance 15 and caveats 15. Values are never repaired or clamped into a passing answer.

## Submission status

This repository package is ready for training and review. It is not yet registered on Telegraph. Remaining entrant steps are listed in `SUBMISSION.md`, including Telegraph MCP evidence, Discord and Guild role steps, adapter training with the reviewed official kit, package hosting, runnable endpoint operation, onchain registration with any required bond, GitHub mission coordination and the final Anjoman form.

## License

MIT. See `LICENSE`.
