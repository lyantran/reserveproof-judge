# Submission pack

## Entry

* Name: ReserveProof Judge
* Track: Evaluator Adapters
* Mission: 02 Stablecoin
* Family: `ASSET_RESERVE_ATTESTATION`
* Intent: `ASSET_RESERVE_ATTESTATION_GENERAL`
* Class: `judgment`
* Version: 1.0.0
* Deadline: 1 January 2027 23:59 UTC

## Pitch

ReserveProof Judge measures whether a reserve answer aligns identity, contract, chain, scope, date, arithmetic and provenance before it declares coverage. It targets the most dangerous stablecoin evaluation error: a correct number attached to the wrong boundary. The package includes 900 referenced preference pairs, ten balanced adversarial failure modes, dated public evidence for USDC, PYUSD and USDT, an auditable companion scorer, tests and a static demo.

## Evidence ready

* 720 training pairs in `data/pairs.jsonl`
* 180 held out pairs in `data/heldout.jsonl`
* Dated evidence in `data/evidence_snapshot.json`
* Diagnostics in `data/evaluation.json`
* Companion scorer in `src/reserveproof/scorer.py`
* Static demo in `demo/index.html`
* Tests in `tests/`

## Remaining entrant steps

1. Join the official Discord and claim the Guild role if required by the entry flow.
2. Install Telegraph MCP from the official Integrations page, create any required account credential with approval, set a clear spending limit, run one meaningful Stablecoin request and save reproducible evidence.
3. Coordinate in Mission 02 with `/claim`, progress updates and `/submit` evidence after exact post approval.
4. Train with a reviewed official participant kit and current foundation files.
5. Export the `lora-v2` safetensors delta and validate plus smoke score the actual package.
6. Host the immutable package at HTTPS or IPFS.
7. Run the runnable endpoint behind public HTTPS through validation.
8. Register through Anjoman Evaluate and the supported onchain flow. Wallet signing, fee address and any bond require entrant approval.
9. Publish the repository and demo outside Muse.
10. Record a two to five minute demo showing exact, scope mix, wrong contract, stale date and unknown cases.
11. Submit the final Anjoman form before 1 January 2027 23:59 UTC with MCP evidence, artifact links, version, tests, baseline diagnostics and limitations.

## Honest limitations

The local package has not yet produced a trained safetensors delta, has not been registered, has no canonical status and has no hidden pair result. Local diagnostics prove data balance only. Network qualification depends on the official hidden competition and reviewer testing.

## Published links and MCP evidence (updated 25 December 2026)

* Public repository: https://github.com/lyantran/reserveproof-judge
* Live demo (GitHub Pages): https://lyantran.github.io/reserveproof-judge/demo/
* Telegraph MCP was run on 25 December 2026 with the request "What is the current depeg risk for the major stablecoins USDC and USDT?" The run cost 0.11 in test credit, consulted 7 providers, and returned low depeg risk for both USDC and USDT. This real MCP run informed the stablecoin reserve-attestation evaluation material in this submission.
