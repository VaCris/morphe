# MORPHÉ v0.3.0 + ATLAS — integration candidate
Experimental continuation on the existing ChatGPT candidate branch, not a release or installed runtime. Original nine-file snapshot remains unmodified in ../v0.3.0-candidate with its original checksum manifest.

## Provenance
- Original ChatGPT snapshot: a8cc242481b026a7042253c03ead4ab464ec4d03.
- ATLAS source: 3960001791af2dd03ec660b6af6919711a10814a, from feat/m1-opencode-normalizer.
- All 12 upstream ATLAS files are reused unchanged within morphe/atlas; the source README includes historical counts. Actual source catalog: 14 text references, 17 visual observations, 14 candidate patterns.
- Reused three independent ATLAS test modules; installer-dependent CORE tests remain in the source branch. Added packet/learning integration tests. The remaining reference guides are copied from the original ChatGPT snapshot.
- New: mandatory scoped retrieval in SKILL.md, references/atlas.md, atlas/packet.py, atlas/learning.py and tests/test_packet.py.
- No private conversation, new human evaluations, raw screenshots, Kilo runtime or CORE installer copied. Private records stay outside Git. Older public evaluation evidence stays in the original snapshot.

## Discovery routing
The full 59-resource registry is now exposed through morphe/atlas/sources.jsonl and source_router.py, with all original metadata preserved and 35 editorial discovery topics and seven primary categories. packet.py includes source counts and separate discovery routes without modifying exact evidence, analogies or research gaps. The guide and SKILL entrypoint require consultation of the complete registry. New tests check registry parity, full routing coverage, specialist precedence, page-type separation, evidence boundaries and invalid records. New resources carry source-level provenance from the public review; no provider was connected or installed. Historical exact evidence is unchanged.

## Section research (ATL-02B)
Six reviewed section-level observations now feed the packet in `section_evidence`, separate from the inherited REF/VIS/PAT catalogs, with one inspected screenshot preview, four public-page text observations and one historical vendor-documentation observation. Candidate transfer is explicitly scoped; original evidence gaps remain unchanged. See morphe/atlas/SECTION-RESEARCH-01.md. Unit validation for the new loader was run locally against synthetic records; full integrated suite and prospective visual evaluation remain pending.

## Comparative visual research (ATL-02C)
Three conditional comparisons now join existing PAT and SEC evidence, with one new directly inspected preview (SEC-007). CMP-001 contrasts Make-Ready and Vooban; CMP-002 and CMP-003 use previously recorded restaurant and consultancy visual observations, not new captures. All comparisons remain candidates. The new comparison module and its five synthetic-fixture unittest methods were executed locally; full checkout and packet regressions are pending. See morphe/atlas/COMPARATIVE-RESEARCH-01.md.

## Evolution candidate (ATL-03–08)
The packet now includes explainable bilingual related retrieval, scoped contraindications/antipatterns and an explicit research queue. Two new text observations of GOV.UK form guidance supplement the hospitality form research; they do not close the visual gap. evolution.py also checks structured contradictory claims and matched first-delivery evaluations. ledger_admin.py provides digest-guarded correction/removal from an authorized private ledger. See morphe/atlas/EVOLUTION.md for operational boundaries and validation. Twelve focused Python tests passed locally against the exact new modules and existing learning/pattern modules; the complete portable suite subsequently passed in GitHub Actions; human transfer validation remains pending.

## Run
From this directory:
```sh
cd morphe
python3 -m unittest discover -s tests -v
python3 atlas/source_router.py --sector interior-design --page-type portfolio-homepage --intent browse-projects --section gallery --topic background --topic typography
python3 atlas/packet.py --sector hospitality --page-type marketing-homepage --intent reserve --section hero --section forms --query 'calendario fecha validación'
python3 atlas/packet.py --sector interior-design --page-type portfolio-homepage --intent browse-projects --section gallery --section forms --analogy creative-services portfolio-index browse-projects
```
See morphe/references/atlas.md for explicit private feedback recording and a manual retrieval path when Python is unavailable. The project requires approval before publication or promotion of new public knowledge; no autonomous writes to public catalogs. The POSIX private ledger is optional, project scoped, and must be explicitly authorized. On platforms without supported permission checks, use exportable drafts.

## Evidence and limitations
Catalogs copied by their original Git blob identities; integration code and tests added for review. The complete portable ATLAS suite was executed in GitHub Actions: 56/56 passed on commit 43fe1e6ead10bd862759397d5acdc787ffaaa185, Python 3.14.4, Ubuntu 26.04.1. [Run 49153290239](https://github.com/VaCris/morphe/actions/runs/49153290239). The branch-only workflow verifies the exact public commit with read-only permissions. Earlier research-batch pending statements are historical. No claim of native ChatGPT installation or changed model behavior. The next prospective experiment must record actual retrieved IDs, gaps, inspected sources, decisions, rendered QA and human evaluation; compare first deliveries under comparable conditions. The previous snapshot is the rollback reference. No merge or production promotion.

## F3 read-only contextual transfer parity

The default packet is unchanged. An explicit `--contextual-transfers` adds the exact F2 allowlist; optionally
provide `--transfer-proposal /authorized/path.json` (the complete synthesis proposal, including
`evidence_transfers`) for structural decision and citation checks. The mirrored
`atlas/contextual_synthesis.py` is byte-checked against canonical CORE synthesis in the root suite.
This is read-only, not native authorization, technical-commitment validation, design approval, a
state migration or a private ledger write. See [F3 cross-runtime parity](../../../docs/F3-CROSS-RUNTIME-PARITY.md).
