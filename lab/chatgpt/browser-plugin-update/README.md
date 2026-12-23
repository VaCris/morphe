# Skills-only ChatGPT plugin candidate

This is the reproducible update builder for the skills-only beta.2 plugin, not a release publication or installer. The browser plugin differs from the Node/Python beta installer and from the larger lab candidate. Keep its existing workflows, manifest identity, icons, license, notices, RC1 guides and historical evidence catalog.

Given the extracted original MORPHÉ browser plugin v0.1.0-beta.1 (public ZIP layout or original installed layout with generated manifest), run from the repository root:

```sh
python3 -B lab/chatgpt/browser-plugin-update/build_candidate.py \
  --base /path/to/extracted/original-plugin \
  --output /path/to/new-MORPHE-ChatGPT-candidate
```

The builder refuses an altered baseline, unexpected files, an existing output, or an unsupported version. It only reads the original and creates a separate candidate v0.1.0-beta.2. It generates a Markdown discovery index with all 59 sources, seven primary categories and 35 ordered topics, deriving entries directly from the same validated registry used by CORE. It adds manual discovery lookup to the original skill and explicitly preserves the historical REF/VIS/PAT evidence boundary. No executable scripts, remote services, native tools, private data or automated knowledge writes are added to the candidate plugin.

For upload, ZIP the candidate contents with plugin.json at the root, excluding .codex-plugin/plugin.json if present (generated at install). On 2026-12-22 the beta.2 ZIP import was verified: 17/17 archive files and 10/10 cloud resources matched; three independent synthetic briefs (creative portfolio, restaurant dashboard and mobile app with no exact evidence) retrieved correct contextual leads across all seven categories. Historical REF/VIS/PAT evidence is unchanged. Keep the original package for rollback. External websites, actual product implementations and human aesthetic approval remain outside these checks.

## F3 development candidate (beta.3 preparation)

The original beta.1→beta.2 builder remains unchanged. Use the separate F3 builder with the immutable
published beta.2 ZIP (SHA-256 pinned), not an installed or modified folder:

```sh
python3 -B lab/chatgpt/browser-plugin-update/build_f3.py \
  --base-zip /path/to/MORPHE-ChatGPT-v0.1.0-beta.2.zip \
  --output /path/to/new-MORPHE-ChatGPT-F3-candidate.zip
```

The deterministic ZIP has 19 files, preserves the plugin identity, icons, license, notices, exact
historical catalog and legacy design guides, and adds two generated static resources for F1 routing
and F2 transfer decisions. No executable scripts, external services or native runtime gate are shipped.
The candidate manifest is beta.3 for development testing only; the published release and repository
package version remain beta.2. Never overwrite a baseline or candidate. Roll back by retaining the
original beta.2 ZIP; no session data is migrated. Import and independent fresh-chat behavior tests
of this candidate are still pending, and publishing requires explicit maintainer review.

## F4.1 section and identity candidate

Use [F4.1](../../../docs/F4.1-SECTION-IDENTITY.md) and `build_f41.py` for the
separate 0.1.0-beta.3.1 ChatGPT candidate. It pin-checks the regenerated original
beta.3 ZIP, adds three static guides, and preserves the F3 router, catalog and
transfer resources byte-for-byte. No change to CORE, release or original ZIP.

## F4.2 candidate (beta.3.2)

Build with `python3 lab/chatgpt/browser-plugin-update/build_f42.py --base-zip <pinned-beta2.zip> --output <new-path.zip>`. The immutable beta.3.1 control is reconstructed and verified before adding the two portable guides. Run `python3 -m unittest discover -s tests -p test_f42_context.py -v` and `python3 tests/test_f42_context.py <pinned-beta2.zip> <new-output-dir>`. The controlled browser trial uses `f42_visual_trial.py --output <dir>` with the pinned CI Playwright environment. Run the complete existing regression workflow; no fixture is evidence of independent installed model generation or human approval.

### F4.6
See [identity diversity protocol](../../../docs/F4.6-IDENTITY-DIVERSITY.md). Build with `python3 -B build_f46.py --base-zip pinned-beta2.zip --output MORPHE-ChatGPT-v0.1.0-beta.3.6.zip`. The previous candidate remains the immediate rollback; published beta.2 unchanged.

### F4.7
See [visual retrieval](../../../docs/F4.7-VISUAL-RETRIEVAL.md). Build with `python3 -B build_f47.py --base-zip pinned-beta2.zip --output MORPHE-ChatGPT-v0.1.0-beta.3.7.zip`. Test `python3 -B tests/test_f47_visual_retrieval.py <pinned-beta2.zip> <new-output-dir>` from repository root. CI retains the candidate for manual import; retain beta.3.6 for immediate rollback.
