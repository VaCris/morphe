# MORPHÉ alpha — local installation with pnpm

Version 0.1.0-alpha.4. Experimental candidate only, not a production release or a registry publication. The original v1–v3 experimental treatments and promotion gates remain unchanged. Alpha.1 was installed with pnpm and discovered by Kilo in the maintainer's environment; alpha.2 installation and limited static QA were subsequently reported locally. Alpha.3 installation and 83 passing tests were reported locally; the next exploratory implementation had a severe visual regression. Alpha.4 agent behavior and OpenCode discovery remain pending.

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

The install command copies SKILL.md, the ATLAS resources (including section candidates), three design/QA guides and the read-only static QA script into .agents/skills/morphe-alpha. It refuses an existing destination and symlinked skill parent directories. It does not install dependencies, configure agent permissions, invoke a model, modify target package.json or write global settings. Use a new directory for a later candidate, or explicitly review and remove the old skill before reinstalling. The installer is not a security sandbox; use trusted local checkouts and a user-controlled project directory.

The expected query returns REF-001 and REF-002 with four visual observations. For discovery, check that Kilo lists the exact name and installed path; do not paste unrelated global skill contents. OpenCode documents the same project compatibility directory; use its skill tool in a new session. Do not reuse the benchmark's deny-all/disable-external-skills profile for normal skill loading. Keep permissions least-privilege and do not enable automatic approvals.

Start a fresh agent session in the target project and explicitly request morphe-alpha, asking for a design proposal first, not code changes. Verify the actual skill-load and ATLAS read/command activity, not just the agent's statement. Example:

> Load morphe-alpha. Propose a design direction for a premium restaurant homepage whose main action is booking. Compare relevant ATLAS references; explain the chosen opening, photo treatment, content hierarchy and mobile variant. Do not create or edit files. Label checks that have not been performed.

A successful discovery or smoke does not demonstrate improved design quality. Later compare rendered artifacts with an equivalent control under the documented evaluation protocol. Never use this alpha to claim production readiness.

## Section-specific composition candidates

```bash
python3 "$TARGET/.agents/skills/morphe-alpha/atlas/patterns.py" \
  --sector hospitality --page-type marketing-homepage --intent reserve --section hero
```

Expected PAT-001 and PAT-002. These are candidate alternatives backed by existing visual observations, not validated designs. Select for the current brief, specify actual geometry, and verify the rendered result. No matching evidence means a research gap. See the repository atlas/README.md for details. Preserve older installations for comparison; alpha.4 does not overwrite them.

## Design system implementation contract

The installed `references/DESIGN-SYSTEM.md` defines concrete identity, layout, media, hierarchy, components and adaptation decisions, with a structural example of bounded layered media. It is not a fixed theme, a CSS framework or a browser verification tool. Its example has not been rendered in the review environment. Use it for substantial implementation and keep existing design systems intact when redesigning.

## Static QA for a plain HTML prototype

```bash
python3 "$TARGET/.agents/skills/morphe-alpha/scripts/qa.py" \
  --project "$TARGET" --entry index.html --require style.css --require script.js
```

Run after creating the actual files. The checker reports a limited set of static defects and pending checks; it does not render, validate interaction or score visual quality. See the installed references/VISUAL-QA.md for scope. Use an existing installation of alpha.1 or alpha.2 for comparison or a fresh target for alpha.4; the installer still refuses overwrites.

## Validation

The maintainer reported 73/73 tests passing and alpha.2 pnpm installation plus the missing-deliverable smoke. Both subsequent visual prototypes had no detected static errors and unchanged shared assets, but visual quality was insufficient. Alpha.3 adds ten tests passing in an isolated copy using synthetic parent observations/resources. The maintainer subsequently reported 83/83 tests, actual-catalog queries and pnpm installation for alpha.3. Its next implementation passed static QA but had major visual overflow. Alpha.4 adds one installation regression test: it failed with the old installer and passed with the new guide bundled; all 11 available tests in the isolated pattern-fixture copy passed. Full 84-test repository regression, pnpm installation of alpha.4, browser verification and agent behavior remain pending. No registry publication.


Six installer tests and twenty ATLAS tests passed in an isolated copy using Node 22.16.0 and Python. That copy contained the original hospitality catalog and synthetic guide fixtures for byte-copy checks; the full seven-reference repository catalog and original guides are bundled by the actual checkout. The maintainer subsequently reported 64/64 tests passing for alpha.1, successful pnpm installation and Kilo discovery. Exploratory implementation outputs had substantial visual and functional defects; no promotion. For alpha.2, eight new static QA tests failed before the script existed and passed after implementation; the new installation test failed with the old installer and passed after bundling the three resources. All nine new tests passed in an isolated copy with synthetic ATLAS and skill fixtures. The maintainer subsequently verified the full 73-test suite and pnpm installation of alpha.2; runtime compliance and improved rendered quality were not established. The review environment cannot clone GitHub directly and has no pnpm. See ../lab/ALPHA-VISUAL.md.

Runtime documentation: https://opencode.ai/docs/skills and https://kilo.ai/docs/customize/skills. Kilo CLI debug commands: https://kilo.ai/docs/code-with-ai/platforms/cli-reference. pnpm scripts: https://pnpm.io/cli/run.
