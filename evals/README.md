# Evaluation infrastructure — M1

OpenCode 1.19.6 is the first runtime, based on the maintainer's local smoke test. Kilo is a compatibility target; Freebuff and Codex are optional future targets. Do not infer compatibility merely from similar CLI flags.

## Offline parser

From the repository root:

    python3 -m unittest discover -s tests -v
    python3 -m evals.adapters.opencode /path/to/events.jsonl --exit-code 0

Pass the actual process exit code, not an assumed zero. The parser reads existing JSONL only; it does not invoke an agent, score design quality, or save results. Keep raw logs and normalized responses in private storage outside the checkout. Synthetic fixtures contain no personal session identifiers.

A successful normalization means a single observed session has complete step lifecycles, text, a normal stop, no reported errors or invalid lines, and a successful process exit. It is not evidence that the agent complied with the prompt. Unknown event types are not treated as proof of tool absence; the tool count covers explicit tool_use events only. Metrics are sums of reported step values, not independent token counts; absent or partially missing metrics are null. The event schema has only been observed on one runtime version and one live smoke run.

## Next gate: isolate and pilot

- Repeat the same short smoke prompt with minimized global configuration, plugins and permissions. Capture stdout, stderr, exit code, model ID and runtime version privately.
- Compare provider-reported token usage; the initial run reported 129,408 input tokens and zero cost. Do not infer the cause from one sample.
- Verify actual config and skill discovery, provider authentication, tool availability and repeatability. A temporary working directory or pure mode alone is not a sandbox.
- Implement an isolated runner only after confirming the launch contract. Run five pilot control samples before larger batches. No paid models or automatic large runs by default.
- Record real control behavior before writing production SKILL.md. See ../docs/BASELINE.md.

No agent benchmark results or production skill are included in this increment.

## CLI and controlled smoke (Linux)

    python3 -m evals.cli list
    python3 -m evals.cli run --scenario B01 --repetitions 5
    python3 -m evals.cli run --scenario SMOKE --execute

The first two commands are offline. Only one SMOKE execution can be explicitly authorized; other scenarios and batches remain blocked. B01–B10 prompts are synthetic text-only pilot versions, not substitutes for full artifact-based benchmark fixtures. The smoke runner creates a private temporary directory under /tmp, uses fresh HOME and XDG directories (including data), inherits no API keys, requests all tools denied in the V1 configuration format, and avoids auto-approval. This may require separate authentication; it is not an OS sandbox and does not eliminate system-managed instructions. Keep evidence private; remove the temporary directory when no longer needed. Do not send raw credentials or private logs.

The timeout applies to the OpenCode run, plus a bounded version check. A 20,000 reported input-token threshold is an exploratory warning gate after the call, not a pre-call limit. Cost is provider-reported, not a billing guarantee. A successful smoke does not prove isolation. No automated scoring, treatment, batch execution or paid-model support is implemented yet.

## Offline failure diagnosis

    python3 -m evals.cli diagnose /tmp/morphe-eval-EXAMPLE

This never invokes a model. It recognizes the observed OpenCode free-quota stream error in the last 64 KiB of the internal log and emits a stable code without echoing raw logs. A null code means no recognized error, not a healthy provider. Live smoke runs poll this same log, stop the process group on a recognized quota error, report periodic activity on stderr, and record failure_code. No automatic retry or model fallback. New runner evidence files have explicit mode 0600; the temporary parent is mode 0700. Other provider errors still require investigation.

## Kilo offline ingestion and exploratory controls

Kilo 7.4.16 emitted six JSONL records for a three-part smoke response: each part was repeated with an identical payload, sometimes with a different envelope timestamp. The observed model was kilo/nvidia/nemotron-3.5-lightning:free; reported input 21,509, total 21,559, cost 0, exit 0. This is one smoke, not a design benchmark or billing guarantee.

    python3 -m evals.adapters.kilo /path/to/events.jsonl --exit-code 0

Pass the actual exit code. The Kilo adapter removes identical known parts using session ID, message ID, event type and part ID; preserves repeated text across distinct parts; rejects conflicting payloads for the same identity; and records raw, duplicate and conflict counts. Unknown events and missing identities are not deduplicated. Keep original logs unchanged. The adapter does not implement streaming part updates or launch Kilo.

Exploratory text-only controls may be run manually in separate empty workspaces with the same named Kilo model and configuration, using synthetic prompts and no auto-approval. Record the exact prompt, runtime version, model, exit code, raw stream and normalized result privately. Existing global configuration is a confounder; do not label these controls isolated or claim formal improvement. No automated Kilo runner, fallback, production skill or batch gate change is included here.
