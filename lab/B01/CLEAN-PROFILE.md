# B01 — Clean Kilo profile

Date: 2026-12-03. Status: text-only smoke successful on the maintainer's machine; matched RED/v2 comparison pending.

## Incident and observation

The first v2 attempt under the configured user environment timed out (90-second limit, exit 124). Its JSONL stream contained only a duplicated step-start event. Internal logs showed auxiliary title inference and repeated streams for an explore subagent (16 recorded stream starts). A failed Figma MCP initialization also appeared. The exact reason for repeated exploration is not established. This attempt is an invalid text-only sample, not a scored design response. Preserve its raw evidence privately.

A temporary config overlay exposed inherited permission rules, so the subsequent smoke used an empty HOME, independent XDG directories, an empty Git workspace, no inherited environment except PATH and a fixed locale, the code agent, and the same named free model. The maintainer reported a successful preflight, no enabled configured MCP servers, and a normal stop with exact text MORPHE_READY. The internal stream log showed one primary code-agent stream and no title or subagent streams.

| Reported smoke metric | Configured profile | Clean profile |
| --- | ---: | ---: |
| Input tokens | 21509 | 2458 |
| Output tokens | 8 | 8 |
| Reasoning tokens | 42 | 35 |
| Total tokens | 21559 | 2501 |
| Cost | 0 | 0 |

Reported input decreased 88.57%. This is an observational comparison of two configurations, not a causal decomposition of token overhead. The successful smoke recorded six raw events, three duplicate events, zero conflicts and zero explicit tool events. Cost is reported usage, not a billing guarantee.

## Matched follow-up protocol

Use Kilo 7.4.16 and kilo/nvidia/nemotron-3.5-lightning:free. Keep the exact original B01 task and frozen treatment-v2.md. Use separate newly created private HOME, XDG and workspace directories for each call; initialize an empty Git repository. Do not import credentials, instructions, skills or settings from the normal profile. Retain raw and normalized evidence outside the public checkout.

Use this config content, the same as the successful smoke:

```json
{
  "permission": {"*":"deny","task":"deny"},
  "agent": {
    "code": {"permission": {"*":"deny","task":"deny"}},
    "explore": {"disable":true},
    "general": {"disable":true},
    "title": {"disable":true}
  },
  "share":"disabled"
}
```

Launch with an empty environment, inherited PATH, LANG=C.UTF-8, fresh HOME, XDG_CONFIG_HOME, XDG_DATA_HOME, XDG_CACHE_HOME, XDG_STATE_HOME and TMPDIR. Set KILO_PURE=1, KILO_DISABLE_PROJECT_CONFIG=1, KILO_DISABLE_EXTERNAL_SKILLS=1, KILO_DISABLE_CLAUDE_CODE_SKILLS=1, KILO_DISABLE_SKILL_SHELL=1 and KILO_CONFIG_CONTENT to the JSON above. These settings describe the observed smoke configuration; their individual effects are not independently verified.

Before each call, inspect the effective code-agent permissions and configuration using the same environment. Require a final deny-all rule with no subsequent non-deny exceptions except the profile's own internal tool-output directory, and no enabled configured MCP servers. Require the runtime version to match.

Use `kilo run --pure --agent code --model kilo/nvidia/nemotron-3.5-lightning:free --format json` with one input argument. Use a 90-second timeout and 5-second forced termination grace period. For each response, require successful normalization, normal stop, nonempty text, known zero reported cost and zero explicit tool events. Inspect the internal logs for exactly one stream with the expected model, provider, primary code agent and no auxiliary activity. Absence of log evidence fails the gate. Stop the series at the first failure, retaining evidence; do not automatically retry or substitute another model.

Collect five RED and five v2 runs, alternating phase order across pairs to reduce systematic order effects. Freeze the inputs before the series and record hashes. Apply the original B01 rubric and predeclared v2 thresholds within the new cohort. Do not combine clean-profile observations with the earlier configured-profile RED or v1 samples for a matched comparison. B01 remains a development case; further scenarios and holdouts are required.

## Limits

This profile is not an operating-system sandbox. Tool denial, clean directories and absence of auxiliary streams in one smoke are useful observations, not proof of all possible isolation properties. Provider routing, runtime-managed instructions, network access and model changes remain possible confounders. No native skill discovery, visual quality, generalization, or production readiness is established.
