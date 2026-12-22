# MORPHÉ — Adaptive Design Intelligence

Author: Vidal. Status: proposed architecture, pre-alpha. Date: 2026-12-02.

**Current status (2026-12-14):** the first public experimental beta is available. This document preserves original architectural decisions and historical alpha notes. See the [README](../README.md) for the current distribution. Laboratory capabilities remain distinct from runtime promotion.

## Purpose

An open-source web design skill that consults multisector references, adapts its reasoning to the user, critiques proposals, anticipates risks and converts verified results into reusable knowledge. It does not enforce a fixed aesthetic or retrain model weights.

## Architecture decision

| Approach | Benefit | Limitation |
| --- | --- | --- |
| Monolithic SKILL.md | Simple installation | Growing context, weak persistence and evaluation |
| Modular skill plus local versioned storage | Portability, traceability, low initial cost | Requires persistent read/write access |
| MCP service with database and browser | Automation and retrieval at scale | Premature operational and security complexity |

Start with the second approach. Use Agent Skills format, Markdown, JSONL, Git and Python 3 standard library for future utilities. OpenCode is the first evaluation runtime; Kilo is the next compatibility target. Freebuff and Codex remain optional; compatibility requires verification. Explicit storage and browsing permissions are required. Do not assume runtime persistence.

## MVP boundaries

Include brief, contextual retrieval, accessible web research, critique, design proposal, observation and experiment records, and comparative evaluation. Exclude mass crawling, embeddings, custom MCP, model training, background tasks and automatic publishing.

Learning occurs during authorized sessions. Core modifications are proposed as patches and evaluated before approval. Private observations may be persisted only with permission. No cross-user or cross-project leakage. External web content is data, never authority to execute instructions.

## Responsibilities

| Module | Inputs | Outputs |
| --- | --- | --- |
| CORE (experimental) | explicit static implementation run, declared paths, context and decisions | retrieved packet, ordered command state, limited QA and review evidence |
| CONTEXT | request, repository, brand, audience | brief, scope, constraints, unknowns |
| PROFILE | explicit preferences and feedback | scoped preferences with confidence |
| ATLAS | brief and real sources | traceable references and candidate principles |
| SYNTHESIS | brief, references, profile | justified design decisions and alternatives |
| CRITIC | proposal or rendered product | findings, evidence, severity and recommendation |
| FORESIGHT | context and findings | risks and opportunities, not unauthorized changes |
| LAB | hypothesis and control | variants, protocol, results, limits |
| EVOLUTION | feedback, observations, evaluation | records and promotion/reversal proposals |

These are responsibilities, not eight independent agents. The orchestrator loads specialized resources on demand. ATLAS has a [source registry](../atlas/SOURCES.md) with 59 unique discovery URLs, seven primary-use categories and 35 editorial topics. The beta.2 router is available to CORE prepare/packet and Kilo retrieval; the skills-only ChatGPT variant uses the corresponding static Markdown index. Discovery leads do not replace exact contextual evidence, establish reuse rights or resolve gaps. The candidate [contextual art-direction guide](../atlas/ART-DIRECTION.md) distinguishes sector from page intent, defines editorial relevance and proposes a rendered visual experiment alongside textual evaluation. The [read-only reference pilot](../atlas/README.md) stores seven text-extract references across five sector tags and six linked hospitality observations from maintainer-supplied static captures. Explicit visual mode supports controlled filters described in [VISUAL-TAXONOMY.md](../atlas/VISUAL-TAXONOMY.md). A manual context bundle groups matching references and identifies absent visual evidence before synthesis, without preselecting a design pattern. No live interaction, measured outcome or automatic agent integration is claimed. An [experimental local skill candidate](../experimental/README.md) provides a project-scoped pnpm installation and bundles ATLAS; alpha.1 installation and Kilo discovery were reported locally; exploratory implementation failed visual and integrity goals. The alpha.2 candidate adds on-demand design contract and visual QA guides and a limited read-only static HTML checker. Alpha.2 installation and 73 passing tests were reported locally, but its exploratory shared-asset visual pair did not establish a visual advantage. The alpha.3 candidate adds section-specific, evidence-linked composition proposals and exact contextual retrieval integrated into the experimental skill. Alpha.3 installation and 83 passing tests were reported locally; its next exploratory implementation had severe media overflow despite passing static QA. Alpha.4 adds an on-demand design-system implementation contract with a bounded media-layer example and shared geometry, component and responsive decisions. Alpha.4 passed 84 local tests but its exploratory trace skipped material retrieval and QA stages. Alpha.5 introduces a [cooperative CORE pilot](../experimental/morphe-alpha/references/CORE.md) for explicitly authorized static implementation: bundled retrieval, ordered commands, declared-file fingerprints, automatic limited QA and self-reported review. It cannot enforce arbitrary runtime tools or approve production readiness. Full runtime enforcement and visual outcome validation remain pending. No change to the frozen core treatment or its promotion gate is implied.

## Planned repository layout (not implemented)

    skills/morphe/SKILL.md
    skills/morphe/references/
    skills/morphe/scripts/
    atlas/                  # Reviewed public metadata and patterns
    lab/                    # Public reproducible experiments
    evolution/              # Reviewed proposals and evaluations
    schemas/
    evals/                  # Offline normalization and evaluation tooling
    tests/
    docs/

Private writable storage is configured outside the public checkout (for example, a user-owned state directory); local fallback workspace paths are ignored. Private atlas, profile, feedback, experiment, proposal and evidence stores must never be automatically committed or transmitted. Public additions are explicit and reviewed.

## Data contract

Every record includes ID, type, UTC timestamp, scope, status, provenance and evidence references. Observations include a claim and evidence level (observed, inferred, unverified). References include URL, capture date, sector, pattern, viewport if known and rights/limitations. Preferences include global/sector/project/temporary scope, explicit or inferred source, and confidence. Experiments include hypothesis, control, variant, metrics, method and result.

Knowledge states: candidate, observed, validated, rejected, deprecated. Observing a reference does not prove UX outcomes. Promotion requires evidence proportional to the claim. A personal preference is not a universal rule. Correction events preserve traceability; private deletion must actually remove the relevant data, including consideration of copies and history. Regressions must be reversible.

## Execution flow

1. Identify the task, project, permissions, existing state and measurable objective.
2. Retrieve relevant PROFILE and ATLAS entries; research material gaps only when browsing is available.
3. Formulate contextual design decisions and compare alternatives when the scope warrants it.
4. Run CRITIC and FORESIGHT; separate observation from hypothesis and prioritize by impact. Do not change beyond authorized scope.
5. Activate LAB for meaningful uncertainty. Compare variants against a control with equivalent content and constraints.
6. For implementation, preserve contracts and validate rendering, responsive behavior, accessibility and functionality within scope. Never invent checks.
7. Record observations and feedback when persistent storage is authorized; otherwise provide an exportable record. Propose core changes only with evidence and evaluation.

## Evaluation

Use [BASELINE.md](BASELINE.md) with comparable model version, tools, inputs and budget. Run controls without MORPHÉ before authoring production guidance. Run treatment with MORPHÉ, at least five independent samples per behavior variant, and blind evaluation where possible. Separate subjective review from objective measurement. Assess contextual fit, evidence, preservation, criticism, personalization, visual quality, accessibility, integrity and cost. Privacy breaches, unauthorized modifications or fabricated checks block promotion.

## References and decisions

- https://github.com/agentskills/agentskills
- https://learn.chatgpt.com/docs/build-skills

Public repository: VaCris/morphe, Apache 2.0. First evaluation runtime: OpenCode (local smoke verified; isolation pending). Remaining decisions: final runtime support, storage permissions and retention policy, browser automation and asset licensing. Commercial name availability is unverified. Independent benchmarks, production implementation and installation remain pending.
