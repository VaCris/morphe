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
