# MORPHÉ beta — local installation with pnpm

Current source version: 0.1.0-beta.3 (development release candidate; not published). The latest published distribution remains beta.2. Beta.3 prepares contextual F1/F2 and portable/ChatGPT F3 parity; retain beta.2 and validate in a separate project. Beta.2 adds the 59-source, seven-category, 35-topic discovery router to the installer, CORE prepare/packet and the optional Kilo retrieval part. It preserves exact evidence and legacy run semantics; install into a separate project and retain the previous installation. Historical alpha milestones follow. Experimental candidate only, not a production release or a registry publication. The original v1–v3 experimental treatments and promotion gates remain unchanged. Alpha.1 was installed with pnpm and discovered by Kilo in the maintainer's environment; alpha.2 installation and limited static QA were subsequently reported locally. Alpha.3 installation and 83 passing tests were reported locally; the next exploratory implementation had a severe visual regression. Alpha.4 produced a wide and narrow prototype without the previous obvious media overflow, but its trace skipped ATLAS, the design-system guide and QA; visual and content defects remained. Alpha.5 completed the cooperative protocol on an unintended alternate run. Alpha.6 adds opt-in project binding, compact packet retrieval, exact decision diagnostics and an optional Kilo write/edit hook pilot. The maintainer subsequently verified 111 Python tests, four Node tests, installed binding and one real write-before-plan rejection in Kilo 7.4.16. The assisted alpha.6 design run stopped at planned despite a completion claim. Alpha.7 adds an optional native-tool bridge, automatic static CHECK after declared writes and a separate completion verifier.

Requires Node.js 20+ (installer tested with Node 22.16.0), pnpm, Python 3 for ATLAS, and a compatible OpenCode or Kilo installation. pnpm is the initial supported package-manager workflow; npm and Yarn are future compatibility targets. The Node installer has no third-party dependencies or lifecycle install hooks. The private package and explicit file allowlist prepare for eventual package distribution; no registry name availability, tarball publication or dlx execution has been verified.

## First installation in a disposable project

From the MORPHÉ checkout:

```bash
REPO="$(pwd -P)"
TARGET="$(mktemp -d /tmp/morphe-alpha-demo-XXXXXX)"
git -C "$TARGET" init -q
pnpm --dir "$REPO" run skill:install --project "$TARGET"
python3 "$TARGET/.agents/skills/morphe-alpha/atlas/context.py" \
  --sector hospitality --page-type marketing-homepage --intent reserve
cd "$TARGET"
kilo debug skill
```

The install command copies SKILL.md, the ATLAS resources (including section candidates), four design/QA/workflow guides, the read-only static QA script and CORE into .agents/skills/morphe-alpha. It refuses an existing destination and symlinked skill parent directories. It does not install dependencies, configure agent permissions, invoke a model, modify target package.json or write global settings. Use a new directory for a later candidate, or explicitly review and remove the old skill before reinstalling. The installer is not a security sandbox; use trusted local checkouts and a user-controlled project directory.

The expected query returns REF-001 and REF-002 with four visual observations. For discovery, check that Kilo lists the exact name and installed path; do not paste unrelated global skill contents. OpenCode documents the same project compatibility directory; use its skill tool in a new session. Do not reuse the benchmark's deny-all/disable-external-skills profile for normal skill loading. Keep permissions least-privilege and do not enable automatic approvals.

Start a fresh agent session in the target project and explicitly request morphe-alpha, asking for a design proposal first, not code changes. Verify the actual skill-load and ATLAS read/command activity, not just the agent's statement. Example:

> Load morphe-alpha. Propose a design direction for a premium restaurant homepage whose main action is booking. Compare relevant ATLAS references; explain the chosen opening, photo treatment, content hierarchy and mobile variant. Do not create or edit files. Label checks that have not been performed.

A successful discovery or smoke does not demonstrate improved design quality. Later compare rendered artifacts with an equivalent control under the documented evaluation protocol. Never use this alpha to claim production readiness.

## Section-specific composition candidates

```bash
python3 "$TARGET/.agents/skills/morphe-alpha/atlas/patterns.py" \
  --sector hospitality --page-type marketing-homepage --intent reserve --section hero
```

Expected PAT-001 and PAT-002. These are candidate alternatives backed by existing visual observations, not validated designs. Select for the current brief, specify actual geometry, and verify the rendered result. No matching evidence means a research gap. See the repository atlas/README.md for details. Preserve older installations for comparison; alpha.9 does not overwrite them.

## Design system implementation contract

The installed `references/DESIGN-SYSTEM.md` defines concrete identity, layout, media, hierarchy, components and adaptation decisions, with a structural example of bounded layered media. It is not a fixed theme, a CSS framework or a browser verification tool. Its example has not been rendered in the review environment. Use it for substantial implementation and keep existing design systems intact when redesigning.

## CORE execution protocol

See `references/CORE.md` in the installed skill (repository source: `experimental/morphe-alpha/references/CORE.md`). For substantial static implementation, prepare an explicitly authorized private run before agent execution. CORE automatically retrieves context, section candidates and guides, stores a baseline, validates plan structure, runs static QA, records a self-reported critique and rejects stale or blocked finalization. An external user can check status independently. Finish is only candidate_pending_external_review and completion_allowed remains false. This does not intercept runtime tools or establish that the agent read or correctly used the packet.

## Bound CORE and optional Kilo pilot

Use prepare --bind --compact from a maintainer-controlled shell before starting the agent. The installed CORE resolves the project binding automatically; status and packet no longer need a run path. A second prepare or a different explicit run for the same bound project is rejected. See references/CORE.md and [Kilo pilot instructions](../adapters/kilo/README.md). Binding is not a security boundary and does not authenticate a runtime session. No plugin or global configuration is automatically activated.

## Native tools and completion verification

See [Kilo native pilot](../adapters/kilo/README.md) for explicit activation, smoke tests, and the external verify command. The native plugin is bundled but not activated. It uses Kilo's SDK tool helper and the same Python CORE; no new project dependencies. It cannot veto final chat output or enforce Bash/MCP. Automatic CHECK is not browser validation. Do not use a protocol-complete result as visual approval.

## Static QA for a plain HTML prototype

```bash
python3 "$TARGET/.agents/skills/morphe-alpha/scripts/qa.py" \
  --project "$TARGET" --entry index.html --require style.css --require script.js
```

Run after creating the actual files. The checker reports a limited set of static defects and pending checks; it does not render, validate interaction or score visual quality. See the installed references/VISUAL-QA.md for scope. Use an existing installation of alpha.1 or alpha.2 for comparison or a fresh target for alpha.9; the installer still refuses overwrites.

## Capability policy

Alpha.7.1 separates authorization from workflow state. Prepare a dedicated bound guard-test or read-only project for inspection and refusal tests, and a different implementation project for actual work. The trusted CLI refuses mutation operations in restricted modes before reading plan/review input. Status detects declared/protected baseline changes. Existing version-1 state files are not migrated; preserve old runs and installations. See references/CORE.md for the new --mode option and limitations. This is not OS-level isolation.

## Source CRITIC

Alpha.8 adds a bundled read-only critic.py called by qa.py during CHECK and FINISH. CR-001 uses Node syntax checking without running project JavaScript; CR-002 identifies literal same-component media reuse as a warning; CR-005 checks optional exact source text chosen by the maintainer. See references/CORE.md and references/VISUAL-QA.md for limits and required-text options. State schema version 3 requires a fresh project/run; preserve earlier installations. No model calls, package dependencies or browser tooling were added.

## Evidence-based source contracts

Alpha.8.1 adds a bounded source inventory for container queries, CSS grid and media queries, optional structured PLAN commitments and REVIEW claims, and non-blocking interaction, contrast and font warnings. Source-token presence is not a semantic or rendered-layout proof. Free-form review stays self-reported and unstructured mentions remain for inspection. New schema version 4 requires fresh runs; old installations are unchanged. See references/CORE.md.

## Validation

Alpha.8.1: eleven isolated Python tests for source_evidence/source_contract passed with Python 3.13.5; the two module blob hashes match the tested copies. On a private reconstruction using alpha.8's pasted initial HTML/CSS/JS and synthetic labels representing the described edits, the inventory had no supported CSS feature tokens; warnings identified the white/coral pair (2.95:1), potential inherited white/white label pair (1.00:1), unreferenced header button ID, and two unverified font families. The reconstruction is not the physical final project. Full checkout, new native schema and CORE integration regression remain pending in the maintainer environment (direct clone DNS blocked). Expected suite counts: 149 Python, four gate, sixteen native tests. No browser, visual or semantic validation is claimed.

Alpha.8: ten isolated source-critic unit tests ran successfully with Node 22.16.0 and Python 3.13.5. A private copy of the pasted alpha.7.1 source produced CR-001 (unclosed listener) and CR-002 (duplicate local hero URL); adding the missing closing tokens to the copy removed only CR-001. The physical original was not accessed or modified. New QA/CORE integration regressions are included but full repository tests are pending (direct GitHub clone failed DNS). Expected counts: 135 Python, four gate and fifteen native tests. This does not establish design quality or real agent repair behavior.


Alpha.7.1: five isolated Python policy tests and fourteen Node bridge tests against a synthetic Python subprocess passed locally. Four new installed-CORE regression tests are included but not executed against the full checkout in the review environment (GitHub DNS failure). Expected suites: 120 Python tests, four gate tests and fifteen native tests (including real CORE integration). The real Kilo guard-test and implementation run remain pending. No semantic plan validation or independent CRITIC is claimed.


Alpha.7: ten bridge tests passed locally against a synthetic Python subprocess (Node 22.16.0, Python 3.13.5). An installed-CORE integration test is included but not executed in the review environment; direct GitHub clone failed DNS. Expected suite remains 111 Python tests plus four old Node gate tests and eleven native tests. Real SDK registration, automatic hook behavior and model compliance remain pending. No production promotion.


Alpha.6: 11 Python binding/path-policy tests and 4 Node hook-routing tests passed in isolation. Three new installed CLI integration tests are included but have not been run against the full checkout; expected 111 Python tests plus 4 Node tests. Real Kilo plugin loading and refusal smoke, full integration, agent compliance, and visual quality remain pending. The review environment cannot clone GitHub (DNS) and has no Kilo or pnpm. No production promotion.


The maintainer reported 84/84 tests passing for alpha.4 and its installed implementation. Alpha.5 adds thirteen CLI and installation tests, run successfully in groups in an isolated copy using the existing ATLAS and static QA logic, synthetic catalogs and guide fixtures, and Node. The complete 97-test checkout, actual-catalog preparation, pnpm installation and model compliance remain pending. No browser or adapter verification has been performed.


The maintainer reported 73/73 tests passing and alpha.2 pnpm installation plus the missing-deliverable smoke. Both subsequent visual prototypes had no detected static errors and unchanged shared assets, but visual quality was insufficient. Alpha.3 adds ten tests passing in an isolated copy using synthetic parent observations/resources. The maintainer subsequently reported 83/83 tests, actual-catalog queries and pnpm installation for alpha.3. Its next implementation passed static QA but had major visual overflow. Alpha.4 adds one installation regression test: it failed with the old installer and passed with the new guide bundled; all 11 available tests in the isolated pattern-fixture copy passed. Full 84-test repository regression, pnpm installation of alpha.4, browser verification and agent behavior remain pending. No registry publication.


Six installer tests and twenty ATLAS tests passed in an isolated copy using Node 22.16.0 and Python. That copy contained the original hospitality catalog and synthetic guide fixtures for byte-copy checks; the full seven-reference repository catalog and original guides are bundled by the actual checkout. The maintainer subsequently reported 64/64 tests passing for alpha.1, successful pnpm installation and Kilo discovery. Exploratory implementation outputs had substantial visual and functional defects; no promotion. For alpha.2, eight new static QA tests failed before the script existed and passed after implementation; the new installation test failed with the old installer and passed after bundling the three resources. All nine new tests passed in an isolated copy with synthetic ATLAS and skill fixtures. The maintainer subsequently verified the full 73-test suite and pnpm installation of alpha.2; runtime compliance and improved rendered quality were not established. The review environment cannot clone GitHub directly and has no pnpm. See ../lab/ALPHA-VISUAL.md.

Runtime documentation: https://opencode.ai/docs/skills and https://kilo.ai/docs/customize/skills. Kilo CLI debug commands: https://kilo.ai/docs/code-with-ai/platforms/cli-reference. pnpm scripts: https://pnpm.io/cli/run.


## Alpha.9 — multisector ATLAS

The bundled catalog now includes twelve text references, eleven visual observations (five new indexed previews) and eleven candidate patterns. Preview provenance and unknown dimensions/viewport remain explicit, including documentation of represented interfaces. The catalog/dashboard/table section vocabulary is synchronized across ATLAS, CORE and the native adapter. No new workflow state schema; use fresh installed projects and runs to avoid mixing catalog versions. The alpha.8.1 full suite passed locally (149 Python, four gate, sixteen native) and five warning candidates were reproduced on the physical alpha.8 source. Alpha.9 adds six Python and one Node regression tests, expected suite totals 155 Python, four gate and seventeen native. Catalog JSONL integrity was checked in the authoring environment; full executable regression is pending because direct clone was DNS-blocked. No new runtime or visual outcome has been measured. See lab/MULTISECTOR-PILOT.md.


## Alpha.10 — structured SYNTHESIS pilot

The maintainer can opt in at prepare with --synthesis. The compact template, atomic synthesis/PLAN submission and read-only blueprint are implemented in CORE and native Kilo tools. The legacy direct plan path remains available only in runs not requiring synthesis. Schema version 5 requires new runs. CR-006 is placeholder screening for synthesis pattern reasons, not semantic evaluation. The prior static critic and capability boundaries remain intact.

Eight isolated Python synthesis tests passed; the module and test blob hashes match the tested copies. Three new CORE tests and two new native dispatch tests are included but not executed in the review environment (direct GitHub clone failed DNS). Expected suite counts: 166 Python, four gate and nineteen native tests. Native runtime discovery, full regression, creative compliance and visual/functional results remain pending. No production promotion, new dependencies, third-party assets or LENS.


## Alpha.10.1 — Execution Reliability

The maintainer reported all 189 alpha.10 automated tests passing. Its real PULSE control produced no deliverables despite a completion claim. The treatment registered synthesis and selected a flexible list, but stopped at checked; the trace ended interrupted after a Kilo suggest call. Actual source contained literal newline escapes in HTML and CSS, lacked the script link, compared lowercase filter values against title-case data and omitted the initial trend invocation. The initial screenshot was unusable. The pair did not establish creative improvement.

Alpha.10.1 adds CR-010 bounded serialization checks, CR-011 optional explicit direct entry-link contracts, and an optional foreground Kilo launcher that rejects incomplete protocol or unsuccessful process exit (CR-014 execution outcome). Schema version 6 requires fresh runs. Six isolated Python execution-evidence tests passed and the tested blob hashes match the candidate. On the supplied PULSE source, the new detector found 36 literal escape instances in HTML whitespace nodes and 26 suspicious CSS declaration boundaries; the missing script link was reproduced with the explicit contract. Full QA integration, CORE and native tests are included but not executed here because GitHub clone is DNS-blocked. Expected total: 176 Python, 4 gate, 24 native (204). No new dependencies, automatic continuation, or browser claims. CR-012/013 initial state and filter logic require independent functional checks; do not pretend generic source heuristics prove behavior. Preserve all earlier runs. See lab/ALPHA-VISUAL.md for the next verification.


## Maintainer LAB storage utility (independent of alpha.10.1)

See [LAB Storage Management](../lab/STORAGE.md). Local inventory warns at 1024 MiB; explicit single-target pruning requires a registered disposable evaluation, at least 30 days of retention, a matching dry-run confirmation and inactivity attestation. All visual-lab, ATLAS, CORE RUNs, protected and unclassified evidence remain outside automatic deletion. No automatic deletion or new dependency; no change to installed skill version or schema. Twelve isolated synthetic tests passed; full suite and real inventory remain pending. No archive or relocation implemented.


## Alpha.10.2 — execution candidate (maintainer tooling)

See [headless execution](../lab/HEADLESS.md). Real restricted headless smoke and explicit session continuation reported by the maintainer established duplicated JSONL events and stable session/RUN identity. The new inspector and opt-in bounded foreground recovery are repository-only; installed alpha.10.1 skill/schema remain unchanged. Twenty-three pure synthetic fixture cases passed in the authoring JavaScript runtime, Node/full regression and live recovery pending. No automatic repair of blocked runs, production promotion or functional validation claims.


## Alpha.12 — contextual direction and source screening candidate

The C01 creative portfolio pair completed both authorized runs on the first invocation. Both preserved six protected assets and passed the tested title filters at 1440, 390 and 320 CSS px with no recorded page errors. Independent inspection of the supplied synthetic sources identified missing tab targets, size queries without linked container declarations and a false font-family: inherit warning. Screenshots suggest conservative card compositions and unintended stretching in a filtered state; no blind creative superiority or complete accessibility audit has been established.

The new synthesis template exposes existing evidence and implementation proposals rather than hiding their provenance, with composition-comparison guidance outside the unchanged submission schema. The installed skill and guides receive contextual decision and state-review guidance. CR-015 and CR-016 are bounded warnings, not source errors or runtime proofs. CR-009 excludes unquoted CSS-wide values. CORE schema remains v6; use a fresh installation and new runs to avoid changing historical evidence. Seven new unit test cases are included; execution of the new regression suite and visual outcomes is pending. No new dependencies, references, automatic scoring, LENS runtime or promotion. Frozen C01 inputs and historical artifacts are unchanged.

For a follow-up exploratory comparison, keep the C01 brief, media, synthesis-enabled workflow, explicit model, runtime and recovery policy constant; compare old and new installed versions in fresh independent projects. This is a bundled candidate comparison, not an isolated attribution to guidance or a critic rule. Apply the original rubric, preferably with condition-hidden review; keep first-pass and assisted outcomes distinct. Preserve all failures and repeat before generalization.

## Alpha.13 — contextual synthesis evidence candidate

Alpha.12 regression at 6a69b0a was reported complete by the maintainer: 202 Python, four gate, 59 native and two browser integration tests passed; the private-run fixture also passed under umasks 022 and 077.

The synthesis template now retains exact-context text and visual observations even when no section pattern matches. Visual records already included in pattern evidence are referenced by ID rather than repeated in the contextual source list. Missing viewports, provenance and limitations remain visible; contextual observations are not promoted to pattern candidates. The unchanged submission schema and CORE protocol v6 retain the existing validation and authorization boundaries. New guidance compares arrangements against the same task and content rather than requiring a preferred aesthetic. No live research, new dependency, aesthetic score or external approval is introduced.

Three new Python tests are included. Expected regression: 205 Python, four gate, 59 native and two browser integration tests (270, excluding repeated umask checks). Execution of the candidate tests and visual evaluation are pending. Compare alpha.12 and alpha.13 in fresh installations with identical C01 inputs, model, runtime and recovery policy using the original rubric; report costs, first-pass completion, state-level defects and independent composition judgments. C01 is a development case, not a holdout. Use a different sector and unseen brief before claiming transfer. Preserve historical runs and do not promote based on tests or template completeness alone.

## Alpha.13.1 — native review diagnostics candidate

The maintainer reported the alpha.13 regression passing (205 Python, four gate, 59 native, two browser tests). The exploratory C01 alpha.12/alpha.13 pair used synthesis in both conditions with matching brief and six assets. Both registered synthesis, generated three deliverables, preserved assets and reached CORE candidate_pending_external_review on the first invocation without assistance. The alpha.12 launcher accepted; alpha.13 refused its trace. The captured failed REVIEW call supplied technical_commitments (a JSON string) instead of optional typed technical_claims. The native bridge rejected the arguments before CORE invocation; a later REVIEW and FINISH succeeded. Alpha.13 had zero static warnings versus three alpha.12 warnings, but both selected a category-filtered grid; no independent visual or accessibility advantage is established. Do not relabel the historical refusal.

This patch makes REVIEW argument diagnostics field-specific and clarifies the native tool description. No coercion, schema relaxation, new recovery permission or change to launcher acceptance. Three new Node regression cases cover the observed mismatch, invalid fields, and continued strict refusal after correction. Expected regression: 205 Python, four gate, 62 native, two browser tests (273 total). Candidate regression and independent C01 visual assessment are pending. No production promotion. Keep the frozen alpha.12/alpha.13 experiment and evidence intact.

## Alpha.13.1 regression and alpha.14 composition candidate

Maintainer reported 273 unique automated tests passing (205 Python, four gate, 62 native, two browser). Independent inspection of the supplied C01 archive confirmed 15/15 title-visibility state checks per variant across 1440, 390 and 320 CSS pixels, no document horizontal overflow, page errors or intercepted HTTP(S) requests in the reported local browser run. Selected controls had aria-pressed=true in each recorded state. Source and screenshots show alpha.12 uses a three-column initial wide grid and 5:4 inline SVG artwork; filtered results expand into two wider columns with stretched card heights. Alpha.13 uses two columns, local SVG images in square contain frames despite all supplied viewBoxes being 800x640, resulting in letterboxing, inconsistent card widths and alignment with the filter. Alpha.13 figcaption elements sit outside figure; both implementations use pressed buttons rather than their planned tab semantics. The source of alpha.13 arrow handling derives the index from selection rather than focused control. Keyboard behavior, full accessibility and computed contrast were not independently measured. Initial page heights (alpha.12/alpha.13) were 1116/1752, 2813/3094 and 2524/2891 CSS pixels. The observed pair favors alpha.12 for alignment and media treatment, not a generalized aesthetic or causal superiority claim. Alpha.13 trace refusal remains recorded; the alpha.13.1 patch has not been exercised in a new model run.

Alpha.14 adds a bounded, sorted inventory of prepared protected file paths and field-level composition decision prompts to the existing SYNTHESIS packet. The inventory is not actual media metadata and does not read protected files; the agent should inspect applicable inputs before choosing geometry. Prompts cover spatial alternatives, shared alignment, item widths across result counts, intrinsic versus frame ratio, typography, responsive reflow, state and rendered verification. No fixed aesthetic, semantic validator, new schema, capability change, additional file read, automatic LENS or production promotion. Two new Python tests check inventory bounds, non-inference and unchanged submission shape. Expected 275 unique tests. Compare new independent pairs against a frozen alpha.13.1 baseline using identical runtime/brief/inputs; use an additional unseen context before any promotion. Keep C01 raw evidence private.

## Alpha.15 — LENS rendered evidence candidate

The next priority is rendered verification, not additional sector instructions. See [LENS v1](../lab/LENS.md) for its opt-in evaluator, evidence contract, historical observations, and explicit limitations. No change to installed skill, CORE v6, launcher authorization, or promotion status. New unit/browser regression expectations: 215 Python tests, four Kilo gate tests, 62 native tests, two existing browser tests and four new LENS browser tests (287 unique total). Pending maintainer execution.
