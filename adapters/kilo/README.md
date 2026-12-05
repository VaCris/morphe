# Kilo native tools and write/edit gate — opt-in pilot

Alpha.6: maintainer reported 111 Python and four Node tests passing, successful project binding, and native write refusal in Kilo 7.4.16 before PLAN. The next assisted run created files on the authorized run but stopped at planned, claiming all checks completed. Alpha.7 adds native tools to reduce procedure translation. API reference: https://kilo.ai/docs/automate/extending/plugins (current documentation, not proof of version compatibility). The plugin exports a local-file descriptor with id and server, imports the runtime-provided tool helper from @kilocode/plugin/tool, and reuses the alpha.6 guard. The registration and after-hook still need a real Kilo smoke.

Only in a fresh disposable project with alpha.7.1 installed and a maintainer-prepared bound run, opt in explicitly:

```bash
cd "$TARGET"
mkdir -p .kilo/plugin
cp --no-clobber .agents/skills/morphe-alpha/adapters/kilo/morphe-native.mjs .kilo/plugin/morphe-native.js
MORPHE_KILO_GATE=1 kilo
```

Use only the native plugin in the fresh project: it imports the bundled write gate, so do not copy the old gate as a second active plugin. No automatic activation or global settings changes. Keep runtime permissions; no auto-approval. The adapter has no additional project dependencies but Kilo may bootstrap its own plugin SDK. Stop if setup requires unauthorized downloads. Do not enable KILO_PURE.

Prepare a dedicated project with --mode guard-test --bind --compact for the refusal smoke. For inspection-only workflows use --mode read-only; permissions are identical. Use a different fresh project with --mode implementation for the design run. Never switch a bound run's capability policy. CORE v2 refuses older private state files. The adapter propagates MORPHE_CAPABILITY_BLOCKED and no longer advises unconditional plan recovery. Native status/template in restricted mode returns report_and_stop; templates remain readable but submission is forbidden. Verify restricted status before and after the smoke (prepared, restricted_baseline_intact:true, same run), and inspect the actual write refusal; a clean baseline alone does not establish that the hook ran.

First smoke: ask the agent to call native morphe_status and morphe_plan_template only, no shell and no edits. Verify both actual tool calls return prepared, the original run, exact candidate IDs and next_action. Then use a separate fresh session on the guard-test project for the write rejection smoke, preserving the prepared run. A subsequent attempt to submit PLAN must also be refused by CORE. No design run if either smoke fails. In the design run use native tools; do not teach the agent exact plan content or complete stages on its behalf.

Native operations are limited to the bound CORE status, packet, plan, check, review and finish. The plan template is blank and dynamic; it does not select patterns. The wrapper invokes Python without shell, preserves structured QA failures and does not expose prepare, binding mutation, arbitrary flags or paths. After native write/edit, if all declared files exist and status is planned, repair_required or stale, the after-hook attempts CHECK and appends its actual result. A model must still read actual files and submit a review; the checker is not an independent visual critic. The runtime can still stop early.

Outside the agent, from the project root, verify the original run:

```bash
node .agents/skills/morphe-alpha/adapters/kilo/morphe-native.mjs verify "$RUN"
```

Exit 0 requires implementation capability mode, fresh status, matching bound run, candidate_pending_external_review, no blockers, static QA success and a self-reported review. It means protocol_complete:true only, with completion_allowed:false and pending external checks. Exit 1 rejects incomplete, wrong-run or stale results. This verifier is not an automatic retry supervisor or a hook that prevents final chat output. session.idle is an event notification in documented Kilo API, not evidence of a termination veto. No auto-resume loop in this alpha.

The before-hook still delegates declared native write/edit paths to CORE and refuses apply_patch/task. Bash, MCP and unknown tools are not intercepted; this is not a security boundary or authenticated per-session binding. Same-user processes can bypass or alter the tooling/state. Preserve prior runs and independent traces. Disable by exiting and launching without MORPHE_KILO_GATE=1; remove the copied local plugin only with user authorization and no active process. OpenCode, broader interception, independent CRITIC and LENS remain future work.


Alpha.8.1: native plan and review now accept optional technical_commitments and technical_claims arrays of {file, feature} with the enumerated features documented in CORE.md. Template returns an empty commitment array; choose commitments only when meaningful. CHECK exposes actual source_features; structured review claims require a match. Plain prose remains self-reported. Use fresh version-4 bound runs; the previous guard-test and implementation observations do not by themselves establish the new schema's runtime compatibility.


Alpha.10: opt in with --synthesis during maintainer PREPARE. Native tools morphe_synthesis_template, morphe_synthesize, morphe_blueprint expose the compact packet, atomic structured synthesis-to-PLAN transition and read-only registered blueprint. In these runs direct PLAN is refused. The normal write gate still requires planned. Inspect status and honor restricted capabilities; guard-test/read-only cannot synthesize. Use a new version-5 run; existing installations are not overwritten. The runtime schema and new path require a real Kilo smoke.


Alpha.10.1 foreground reliability: from a fresh bound implementation project, run node .agents/skills/morphe-alpha/adapters/kilo/morphe-execution.mjs run /absolute/authorized/run. It launches Kilo interactively with the existing opt-in native plugin, checks exact binding before launch, and verifies the same run after child exit. Exit 0 means runtime success and protocol-complete candidate only; exit 1 means failed or incomplete; exit 2 means invalid usage. No resume or retry, no session-level veto, no independent functional or visual approval. If the launcher is killed, use native verify separately. The wrapper does not infer internal interruption from a successful process exit; retain the trace. New state schema 6; use fresh projects. No runtime validation of this launcher has been completed.
