# F3 — cross-runtime and ChatGPT skill parity

Development preparation for beta.3, based on integrated F2 commit
`f28aea0a1b518516d97598f274bb1887de3a7590`. No release, main, beta.2 tag, package version,
installed ChatGPT plugin, private storage or catalog entries are modified.

## F3.1 — compatibility inventory and control

The F1 discovery router and exact catalogs in CORE and the portable ATLAS lab are byte-identical.
The published skills-only ZIP is different: its static discovery index retains topic ordering and
category membership, but does not contain numeric cross-topic priorities, normalized intent aliases,
sector/page hints or the F2 exact transfer allowlist. The original historical VIS table links each
observation to a REF, but the two can have different intent lists (e.g. hospitality product-feature
request-demo matches VIS-005, VIS-006 and PAT-003 but not REF-003). Using the parent's intent as the
visual observation's intent is not equivalent.

The control ZIP is the published asset, SHA-256
`5d38fbe7697bd3f1af32901b951aa52813c49c90e1f71f4cc8829089539b36fa` (17 files).
The F1 fourteen frozen retrieval cases and F2 eighteen matched cases remain unchanged. F3
adds five synthetic independent prompt *inputs* with explicit preclassified task/sector/page/topic
criteria: mobile app prototyping, store listing screenshots, dark operational interface, design
system despite a conflicting selected category, and an unknown context. These are deterministic
routing tests, **not** independent model runs or an aesthetic benchmark.

## F3.2 — portable read-only transfer contract

The default portable ATLAS packet is unchanged. The `--contextual-transfers` flag exposes the
same exact contextual transfer inventory as CORE, using the existing retrieval packet, with no
binding/state writes. An explicitly named `--transfer-proposal` JSON file (the complete synthesis
proposal with evidence_transfers) validates synthesis shape and typed evidence citations. The
canonical synthesis module is mirrored byte-for-byte and tested to prevent drift. The portable
packet does not check technical commitments against declared files, authorize writes, set a CORE
state, or verify rendered artifacts. Native Kilo/CORE retain their existing opt-in v8 behavior.

## F3.3 — skills-only candidate and manual parity

`lab/chatgpt/browser-plugin-update/build_f3.py` reads the checksum-pinned original ZIP without
extracting or modifying it, creates only a new output path, and generates a stable ZIP with sorted
paths and fixed ZIP metadata (stored entries, deterministic bytes). The beta.3 candidate manifest is
a development identifier; it preserves plugin identity and all other manifest fields. The published
package version is untouched. The original beta.1→beta.2 builder remains unchanged.

Two new Markdown resources:
- ATLAS-ROUTING.md: all 35 numeric topic rank lists, seven category ID lists, exact normalized
  intent aliases, sector/page hints, page classifications, unique ID routing and first-six recommendations.
  Source names, URLs and provenance remain in ATLAS-DISCOVERY.md.
- ATLAS-TRANSFERS.md: all 14 REF, 17 VIS and 14 PAT records with exact individual intent, sector,
  page type, evidence use, recorded viewport, section and linked IDs. It separates SRC, preview,
  text, candidate, missing evidence and actual live inspection. Manual checklists are not CORE receipts.

The 19-file candidate includes no Python, JavaScript, MCP services, runtime authorization,
persistent learning or automatic updates. Original branding, notices, historical catalog and
design guides are byte-identical.

## F3.4 — independent deterministic parity and physical package checks

Root tests use a second interpreter of the generated **Markdown** tables rather than calling the
canonical router to retrieve manual results. They compare full queues, reason sets and first-six
recommendations for 14 frozen F1 cases + 5 new prompts, and exercise the actual portable
source_router CLI for the five new prompts. The manual applicability index is compared with CORE
for every cataloged context/intent and the frozen F2 cases, including independent REF and VIS
intents. All 18 F2 cases are submitted to the portable CLI and audited via the static data:
9 valid should pass, 9 unsupported should fail. The actual base ZIP is built twice with identical
outputs; verify the exact allowed paths, preserved bytes, guide links, manifest identity, absence
of executable payloads, base checksum and rejection of overwrite/altered input. CI reads the
public original asset by exact URL and fails on digest mismatch or download failure.

## F3.5 — review, rollback and limits

Require full PR CI, maintainer review, develop-only merge and full post-merge CI. Verify main,
beta.2 tag, all published asset digests and untouched lab branches. Keep the original beta.2 ZIP
and install it again only if an explicitly authorized future candidate import needs rollback.
Do not edit older CORE state or overwrite an installed complement. Do not publish a beta.3 release.

A local deterministic candidate and read-only portable checks cannot establish real ChatGPT model
adherence, live reference availability, visual quality, usability or functional behavior. Real account
import, independent fresh-chat trials, visual review and any final publication remain explicit
release-candidate checks for F4. The manual guide is not an enforcement mechanism.
