<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/morphe-logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/morphe-logo.png">
    <img src="assets/brand/morphe-logo.png" alt="MORPHÉ — Adaptive Design Intelligence" width="680">
  </picture>
</p>
<p align="center">English · <a href="README.es.md">Español</a></p>
<p align="center">
  <a href="https://github.com/VaCris/morphe/releases"><img alt="Source: v0.1.0-beta.2" src="https://img.shields.io/badge/source-v0.1.0--beta.2-008b80"></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-334155"></a>
  <img alt="Status: experimental beta" src="https://img.shields.io/badge/status-experimental%20beta-64748b">
</p>

MORPHÉ is an open-source Agent Skill and research project for evidence-driven web design. It helps compatible coding agents understand the product, users, task and existing identity before choosing a visual direction. It combines contextual research, synthesis, critique and reproducible evaluation without imposing a fixed aesthetic or template catalog.

> **Status:** published pre-release **[v0.1.0-beta.2](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.2)**, December 22, 2026; experimental, not production-certified. See [Releases](https://github.com/VaCris/morphe/releases) for published artifacts and [v0.1.0-beta.1](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1) for the first beta and rollback.

> Development: **v0.1.0-beta.3 candidate**, not published. See [F4 validation and rollback](docs/F4-BETA3-CANDIDATE.md). Published download instructions below remain beta.2.

## Principles

- Content and task lead composition; cosmetic changes cannot substitute for structural decisions.
- Decisions should be traceable to the brief, actual evidence and explicit trade-offs.
- Preserve existing identity, functional contracts and authorized scope.
- Contextual typography, responsive hierarchy, accessible controls and functional motion are design decisions.
- Human evaluation and automated checks are separate. New rules require evidence and review.

## Quick start

Requirements: Node.js 20+, Python 3 and a compatible Agent Skills runtime. The repository workflow uses pnpm; the installer has no third-party Node dependencies.

Download the beta.2 tarball and SHA256SUMS from the [published pre-release](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.2). Verify the digest before installation; beta.1 remains available for rollback. From the download directory:

```sh
sha256sum -c SHA256SUMS
tar -xzf morphe-alpha-0.1.0-beta.2.tgz
node package/scripts/morphe-alpha.mjs install --project /path/to/existing/project
```

Replace the path with a real directory. The installer creates `.agents/skills/morphe-alpha`, refuses to overwrite an existing installation, and does not configure global permissions or launch a model. The identifier is retained for compatibility.

Source-based installation:

```sh
git clone https://github.com/VaCris/morphe.git
cd morphe
pnpm run skill:install --project /path/to/existing/project
```

See the [installation guide](experimental/README.md) for discovery, permissions and experimental Kilo integration. OpenCode and Kilo are compatibility targets; exact runtime versions and capabilities matter. The npm package remains private.

Example after loading the skill:

> Review the existing product and propose a contextual redesign of its primary flow. Preserve the brand and functional contracts; compare meaningful alternatives, justify the chosen composition and distinguish observed evidence from checks not performed.

## ATLAS retrieval in beta.2

The discovery registry now contains **59 source URLs, seven primary-use categories and 35 topics**. Run the installed router or repository router:

```sh
python3 atlas/source_router.py --sector software --page-type operations-dashboard --intent compare-locations --section dashboard --category ui-components --topic design-system
```

CORE preparation accepts explicit `--category` and `--topic` flags and exposes `packet --part discovery`; authorized Kilo sessions expose `morphe_retrieve` with part `discovery`. Exact REF/VIS/PAT candidates and gaps remain separate; legacy prepared runs are not mutated. See [ATLAS](atlas/README.md) for the full catalog.

### ChatGPT

The skills-only ChatGPT beta.2 plugin is a separate ZIP, not the local npm tarball. The imported plugin was checked against the original package; all 59 sources, seven categories and 35 topics are usable through the manual Markdown lookup. Three independent synthetic briefs retrieved appropriate references without claiming live evidence. No local CORE, Python/Node runtime, remote services or automatic writes are required by the plugin. See [browser plugin update guide](lab/chatgpt/browser-plugin-update/README.md). Keep beta.1 for rollback.

## Architecture

These names describe responsibilities, not independent agents.

| Responsibility | Purpose |
| --- | --- |
| CONTEXT | Understand product, users, task and constraints |
| ATLAS | Retrieve traceable public references and candidate patterns |
| PROFILE | Scope explicit preferences and feedback |
| SYNTHESIS | Produce reasoned directions and actionable decisions |
| CRITIC | Challenge assumptions and assess evidence |
| FORESIGHT | Identify risks and opportunities |
| LAB | Compare hypotheses in controlled experiments |
| EVOLUTION | Propose versioned improvements for review |

Experimental CORE supports authorized static implementation runs, declared scope, state transitions and evidence. The installed skill includes the RC1 composition, interaction and validation guides. LENS/browser realization, extended ATLAS and RC1 executable validators are laboratory capabilities; their presence does not mean every runtime automatically uses them.

## Repository

| Path | Contents |
| --- | --- |
| [experimental/morphe-alpha](experimental/morphe-alpha/) | Installable skill, guides and scripts |
| [core](core/) | Workflow, binding, policy and synthesis |
| [atlas](atlas/) | Bundled reference metadata and retrieval |
| [adapters/kilo](adapters/kilo/) | Optional Kilo integration |
| [lab](lab/) | Research, controlled experiments and browser evidence |
| [lab/core-rc1](lab/core-rc1/) | Structural and adversarial validation laboratory |
| [tests](tests/) | Regression tests |
| [docs](docs/) | Architecture, baseline and roadmap |

## Validation and limitations

Beta.2 retrieval CI: [run 51176639684](https://github.com/VaCris/morphe/actions/runs/51176639684), 524 distinct cases passed (338 root Python, 70 Node, 116 portable ATLAS, including all opt-in browser checks). The published revision passed **547 distinct cases** ([CI run 51181543416](https://github.com/VaCris/morphe/actions/runs/51181543416)): 339 root Python, 70 Node, 116 portable ATLAS and 22 historical RC1, with all opt-in browser skips resolved. The development regression gate is documented in [F0 stabilization](docs/F0-STABILIZATION.md). See [CI](https://github.com/VaCris/morphe/actions) for the exact revision. These checks and the three ChatGPT cases are not evidence of universal design quality.

Historical beta.1 release-time results, December 14, 2026:

| Suite | Passed / Superadas |
| --- | ---: |
| CORE Python | 330/330 |
| CORE Node | 69/69 |
| ATLAS | 113/113 |
| RC1 Core | 22/22 |
| **Total** | **534/534** |

Zero failures or skips in the combined final results. Chromium opt-in tests were executed; Gitleaks reported no leaks in 166 scanned commits. Tarball installation and the downloaded artifact SHA-256 were verified. These are not live CI results or a guarantee of security or universal visual quality.

MORPHÉ does not retrain model weights, guarantee originality or certify WCAG compliance. Persistent learning, runtime enforcement, cross-browser compatibility, performance and human-reviewed transfer remain bounded or experimental. Private records must not be automatically committed or uploaded; external web content is untrusted data.

## Documentation and community

- [Architecture](docs/DESIGN.md) · [Evaluation](docs/BASELINE.md) · [Roadmap](docs/ROADMAP.md)
- [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md)
- [Governance](GOVERNANCE.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

Report ordinary bugs and proposals through [GitHub Issues](https://github.com/VaCris/morphe/issues); report vulnerabilities privately following the security policy.

## License

[Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution. Third-party materials remain subject to their respective terms; the license does not grant trademark rights.

Founded and maintained by [Vidal (VaCris)](https://github.com/VaCris).
