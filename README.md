# MORPHÉ

**Adaptive Design Intelligence by Vidal.**

MORPHÉ is an open-source research project for a web design agent skill that learns from real websites, adapts to individual workflows, challenges design decisions, and builds reusable knowledge through controlled experiments.

> Status: first beta candidate (v0.1.0-beta.1). Experimental Agent Skill for local installation. Not production-certified.

## The approach

MORPHÉ does not prescribe an aesthetic. It studies the context, retrieves relevant cross-industry references, proposes design directions, critiques them and records evidence from authorized sessions. It learns from failures as well as successes without treating personal taste as universal truth.

| Capability | Responsibility |
| --- | --- |
| CONTEXT | Understand the product, audience and constraints |
| ATLAS | Curate traceable multisector references |
| PROFILE | Adapt to user and project preferences |
| SYNTHESIS | Translate principles into contextual design decisions |
| CRITIC | Challenge assumptions and evaluate proposals |
| FORESIGHT | Anticipate risks and opportunities |
| LAB | Compare hypotheses against controls |
| EVOLUTION | Improve knowledge and propose evaluated rule changes |

The modules are conceptual responsibilities, not separate agents. Initial implementation will use a modular Agent Skill and local persistence. Public reference metadata and reproducible findings are distinct from private user memory, which must never be committed or uploaded automatically.

## Start here

- [Architecture](docs/DESIGN.md)
- [Baseline evaluation protocol](docs/BASELINE.md)
- [Roadmap](docs/ROADMAP.md)
- [Contributing](CONTRIBUTING.md)
- [Governance](GOVERNANCE.md)
- [Security](SECURITY.md)
- [Changelog](CHANGELOG.md)

Try the [local experimental pnpm installation](experimental/README.md). Distribution is through GitHub pre-releases; the npm package remains private. Contributions to the evaluation protocol and design are welcome.

## License

[Apache License 2.0](LICENSE). Third-party references and assets remain subject to their own terms.
