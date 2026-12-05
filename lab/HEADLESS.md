# Alpha.10.2 execution candidate: Session Inspector and Bounded Recovery

Scope: maintainer-only Linux foreground utilities in the repository. Installed alpha.10.1 skill, CORE schema v6, existing foreground launcher and frozen treatments are unchanged. No new dependencies (Node 20+, Python 3, GNU timeout, installed Kilo). No automatic publishing or external review claims.

## Observed basis

Maintainer reports two real headless invocations on Kilo 7.4.16 with an explicit free Ultra model. Each emitted 12 records, six unique; one native status call; normal stop; exit zero. Explicit session continuation retained the session identity and produced new message IDs; same restricted RUN remained prepared, its state digest unchanged and restricted baseline intact. This establishes cooperative read-only continuation, not implementation recovery, sandbox security or design quality. No private captures, paths or IDs are published.

## Inspector

    pnpm run lab:inspect /private/evidence/events.jsonl [expected-session]

Recognizes the observed step_start, tool_use, text and step_finish event shapes. Events keyed by session/message/part/type collapse when structurally identical or when only the outer integer transport timestamp differs by exactly one millisecond from the first emission (the observed R01 jitter). The inspector reports timestamp_variant_duplicates separately; no sliding tolerance, nested timestamp, tool result or metric changes are accepted. Conflicting duplicates, reused call IDs, mismatched sessions, replayed messages and unrecognized/error events are rejected. A terminal stop with matched steps is required. Token/cost figures are reported only when all unique step finishes carry complete numeric metrics. No raw prompt or tool output in the report, but session and RUN identifiers remain private. Unknown tools or tool failure veto automatic recovery. No universal support for future Kilo versions.

## Launcher

Create a fresh bound implementation RUN and install the native Kilo plugin as in alpha.10.1. Keep prompt and evidence outside the project. Supply an existing private user-owned evidence parent outside the repository, project and RUN.

    pnpm run lab:headless run --project /absolute/project --run /absolute/run --model kilo/nvidia/nemotron-3-ultra-550b-a55b:free --prompt-file /private/brief.txt --evidence-parent /private/evidence --recover 0 --budget-seconds 300

Default recovery count is zero. Explicit --recover 1 or 2 authorizes at most that many additional invocations, same session, same model, same RUN. Budget is 30–900 seconds for launcher loop including CORE status calls; GNU timeout limits the foreground invocation with a two-second kill grace. Logs are streamed to private files and inspection refuses either log above 8 MiB; this is not a hard log-size quota or OS resource sandbox. Detached descendants, process termination/cleanup and evidence writes are outside strict wall-clock guarantees. Keep all other agents and processes out of this project during the run. The RUN-local lock coordinates only this launcher; a crash may leave it behind, inspect before manual removal. The status check, file digest and lock are cooperative, not a malicious-concurrency defense.

Recovery is deliberately narrower than ordinary CORE repair: only normal zero exit and complete known trace with successful native status for the authorized implementation, no tool errors or unrecognized tools, fresh independent CORE status with no blockers, and strict stage progress from prepared/planned to checked/reviewed or checked to reviewed. Same-stage file changes alone do not authorize recovery. No retry on abort, signal, provider/process error, stale state, missing synthesis, replay, missing evidence, protected changes reported by CORE, repair_required, or no progress. Candidate acceptance additionally requires existing verifyProtocol and normal runtime/trace. No auto review or finish outside model actions. A zero exit is only candidate pending external review.

Each invocation gets separate private JSONL, stderr and result. First-pass outcome is recorded separately from assisted results. Never pool first-pass and assisted runs; use identical recovery settings in matched conditions. No automatic evidence cleanup. Existing LAB storage warning and retention policy remain unchanged.

## Verification

    node --test tests/test_session.mjs
    pnpm run test:kilo-native
    python3 -m unittest discover -s tests -v
    pnpm run test:kilo-gate

The 23 pure synthetic fixture cases passed in the authoring JavaScript runtime using the same function definitions; the Node test runner, synthetic launcher integration tests, full repository regression and real implementation recovery remain unverified here. Test first on a fresh synthetic implementation, never resume the historical PULSE pairs. Functional/browser evaluation remains a separate gate. No promotion to production.

## Alpha.10.2.1 — transport timestamp regression

The maintainer reported 243/243 local tests passing and successful inspection of both restricted traces. LAB-R01 then reached checked with all five required-text contracts passing, exit zero and no CORE blockers, but the launcher refused the trace. Diagnostic counts: 30 records, 15 unique identities, 13 exact duplicates and two duplicates differing only by 1 ms in the outer timestamp (one step_finish, one write tool_use). No automatic continuation occurred. The patch is limited to duplicate classification; no recovery policy, installed skill or protocol version change. Eight additional synthetic regression tests cover the observed shape and negative cases. Reinspect the preserved R01 trace offline before attempting a fresh implementation. The original refusal remains historical evidence; a successful offline inspection does not prove live recovery. No raw private events are committed.

Isolated Node 22 verification: all 31 inspector tests passed, including the eight new cases; published module and test blob hashes match the tested copies. Full repository regression and offline inspection of the original R01 capture remain pending.
