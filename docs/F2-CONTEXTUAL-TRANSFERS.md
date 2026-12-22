# F2 — contextual reference transfer and synthesis

Development preparation for beta.3, restricted to develop. This is an opt-in technical gate for the existing cooperative static implementation protocol, not an aesthetic generator or an agent training system. No registry, exact evidence catalogue, release version, main, published beta.2 artefact or installed ChatGPT plugin is changed.

## F2.1 — matched control and falsifiable hypothesis

The control is develop commit `be8c6e3739feddbfd5643137946f849331588b4e` (F1 integrated). Existing structured synthesis validates alternative descriptions, blueprint shape, and exact PAT decisions; it does not type the evidence claims in free prose. Hypothesis: a maintainer-enabled typed transfer contract should accept valid contextual hypotheses and reject unsupported references, evidence-type substitution and cross-section patterns, without forcing evidence where a gap exists or changing prior contracts.

[Matched fixtures](../tests/fixtures/contextual-transfer-cases.json) freeze the exact context/pattern group digests and the original synthesis submissions. Eighteen synthetic cases were specified before implementing the gate: nine valid and nine invalid. Scope includes hospitality, interior-design, furniture, infrastructure monitoring, commerce operations, creative-services, technology consulting and an unknown banking context. The original implementation accepted all 18 valid-shaped synthesis payloads containing the corresponding claims in free text. This demonstrates the lack of a typed assertion gate, not that the model would generate every bad claim or that prior visual designs were wrong. Treatment uses the same claims and exact packet, plus explicit transfer rows.

## F2.2 — provenance-aware applicability

New F2 runs prepare with `--synthesis --contextual-transfers` in implementation mode. The prepared exact packet defines the allowlist, not guessed IDs or submitted URLs.

| Record | Permitted use |
| --- | --- |
| REF text extract | text_context: hypothesis informed by recorded text, never visual proof |
| VIS screenshot preview | visual_composition: hypothesis only, unknown viewport |
| VIS actual screenshot | visual_composition or the actual recorded wide/narrow class |
| PAT candidate | pattern_candidate, only in its exact section and when selected |
| SRC discovery lead, unreturned ID, out-of-context ID | Not evidence; reject citation |

A source can inform a proposed section without proving that the source contains that section; only exact PAT candidates have section-level applicability. A pattern is still a candidate, not verified behavior. The inventory retains exact provenance and limits, without ranking an aesthetic winner.

## F2.3 — contextual synthesis

The authorized synthesis template adds `contextual_transfer_contract` and one `evidence_transfers` row per requested section. Each row declares an approach (candidate_pattern, contextual_hypothesis, original_hypothesis or research_pending), typed evidence IDs, rationale and planned verification. Every chosen PAT must be cited in its own section, rejected PATs cannot be used, and original/pending hypotheses must cite nothing. A gap is a legitimate outcome, including completely unknown contexts.

The gate rejects malformed/duplicate/unreturned citations, section omission, cross-section PAT transfer, unsupported evidence use and placeholder decisions. It checks only the structured fields; prose may still be false or superficial. The report preserves pattern gaps and missing recorded viewport classes among cited evidence, without asserting live responsiveness. Validation occurs before atomic state persistence. `contextual_transfer_review.status=structural_checks_passed` means a structural receipt, never human approval. `quality_verified=false`, `completion_allowed=false` and planned verification remain explicit.

The new mode is intentionally maintainer opt-in and uses state protocol v8 so older CORE versions reject it rather than silently bypassing its gate; old v6 synthesis and PLAN payloads, SC01 v7, existing stored runs and portable retrieval packets remain unchanged. The native bridge can transport the additive rows and checks the receipt when the mode is enabled. The portable skill guide describes the analogous manual distinction; it does not claim runtime enforcement. ChatGPT skills-only adaptation and cross-runtime parity remain F3.

## F2.4 — matched local evaluation

| Metric | Control | F2 treatment |
| --- | ---: | ---: |
| Valid cases accepted | 9/9 | 9/9 |
| Unsupported cases accepted as well-formed free text | 9/9 | 0/9 as typed transfers |
| Exact context/pattern payload digests preserved | 18/18 | 18/18 |
| Human visual approval or live reference inspection | Not measured | Not measured |

The negative cases test section mismatch, REF-as-visual, screenshot preview-as-viewport, foreign PAT, SRC-as-evidence, fabricated ID, rejected PAT and intent mismatch. Positive cases include genuine screenshot, preview, candidate transfer, text-only context and an original design with no reference. Thirteen Python tests and three Node tests were added, covering the matched fixtures, transactional failure/read-only behavior, existing synthesis compatibility, exact retrieval, native transport, completion receipt and an actual installed native bridge. The physical tarball CI smoke also exercises new opt-in synthesis. No provider was called, no new design rendered or evaluated by a human and no usability/originality improvement is asserted.

## F2.5 — integration gate

Require full PR CI, maintainer review, develop-only merge and full post-merge CI including historical browser tests. Verify main, tag beta.2 and all published asset digests; preserve all old catalogue contents. Do not publish or update the installed beta.2 ChatGPT skill. Human aesthetic and independent task validation remain separate, and structural admissibility alone cannot promote a pattern.
