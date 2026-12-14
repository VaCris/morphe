<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/morphe-logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/morphe-logo.png">
    <img src="assets/brand/morphe-logo.png" alt="MORPHÉ — Adaptive Design Intelligence" width="680">
  </picture>
</p>
<p align="center">English · <a href="README.es.md">Español</a></p>
<p align="center">
  <a href="https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1"><img alt="Release: v0.1.0-beta.1" src="https://img.shields.io/badge/release-v0.1.0--beta.1-008b80"></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-334155"></a>
  <img alt="Status: experimental beta" src="https://img.shields.io/badge/status-experimental%20beta-64748b">
</p>

MORPHÉ is an open-source Agent Skill and research project for evidence-driven web design. It helps compatible coding agents understand the product, users, task and existing identity before choosing a visual direction. It combines contextual research, synthesis, critique and reproducible evaluation without imposing a fixed aesthetic or template catalog.

> **Status:** first public experimental beta, [v0.1.0-beta.1](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1), released December 14, 2026. Not production-certified.

## Principles

- Content and task lead composition; cosmetic changes cannot substitute for structural decisions.
- Decisions should be traceable to the brief, actual evidence and explicit trade-offs.
- Preserve existing identity, functional contracts and authorized scope.
- Contextual typography, responsive hierarchy, accessible controls and functional motion are design decisions.
- Human evaluation and automated checks are separate. New rules require evidence and review.

## Quick start

Requirements: Node.js 20+, Python 3 and a compatible Agent Skills runtime. The repository workflow uses pnpm; the installer has no third-party Node dependencies.

Download the tarball and SHA256SUMS from the [official beta](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1). From the download directory, on Linux or another shell with the corresponding utilities:

```sh
sha256sum -c SHA256SUMS
tar -xzf morphe-alpha-0.1.0-beta.1.tgz
node package/scripts/morphe-alpha.mjs install --project /path/to/existing/project
```

Replace the path with a real directory. The installer creates `.agents/skills/morphe-alpha`, refuses to overwrite an existing installation, and does not configure global permissions or launch a model. The identifier is retained for compatibility.

Source-based installation:

```sh
git clone --branch v0.1.0-beta.1 https://github.com/VaCris/morphe.git
cd morphe
pnpm run skill:install --project /path/to/existing/project
```

See the [installation guide](experimental/README.md) for discovery, permissions and experimental Kilo integration. OpenCode and Kilo are compatibility targets; exact runtime versions and capabilities matter. The npm package remains private.

Example after loading the skill:

> Review the existing product and propose a contextual redesign of its primary flow. Preserve the brand and functional contracts; compare meaningful alternatives, justify the chosen composition and distinguish observed evidence from checks not performed.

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

Reported release-time results, December 14, 2026:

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
