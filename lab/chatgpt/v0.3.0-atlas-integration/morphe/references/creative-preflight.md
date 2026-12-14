# Creative synthesis preflight — candidate v1

Scope: substantive visual direction work for marketing pages and material visual redesigns. Not mandatory for focused fixes, task-first operational UI, or briefs that intentionally prescribe one direction. This is a local evidence contract and a structural warning, not a visual intelligence model, runtime enforcement, or originality score.

## Working sequence
1. Establish the real task, protected invariants and optional content. Separate what must survive (brand assets, factual content, working routes, controls) from what may be removed, combined or reorganized.
2. Run ATLAS packet.py for the exact task, inspect relevant visual references and actual content/assets. Identify which evidence is missing. Collect original/licensed critical assets locally before claiming a finished visual study. A text extract is not a visual observation.
3. Develop three independent visual hypotheses from the content, not CSS variants of one shell. Start with a hierarchy, reading path, media strategy, typography, spatial composition and meaningful interaction. Use different relationships between content, not novelty for its own sake. Observe references by section and describe specific adaptations and limits. Compare actual desktop/mobile renders; preserve necessary invariants even when the flow is shared.
4. Run creative_gate.py compare A.html B.html C.html to inspect the static content-flow warning. When links/headings coincide, inspect the rendered composition and justify concrete differences and why the flow must stay. If not justified, discard the shared shell and restart. Do not change required navigation to defeat a warning.
5. Run creative_gate.py review manifest.json before handing off a visually grounded set of directions. A blocked result permits transparent work-in-progress delivery only, never a claim of verified visual fidelity. Ready_for_human_review is evidence readiness only. Choose a direction using human judgment and observed tradeoffs.
6. After repeated categorical human rejection (two successive material revisions with the same failure), stop expanding the rejected composition. Audit its actual renders, prior better-rated examples, resources and research. Reformulate the design question before constructing another candidate. Do not infer a universal law from one evaluator.

## Manifest contract
All paths relative to the private manifest directory. Each file object contains path and sha256. Keep assets, actual references, renders and private evaluations out of public Git.

- schema: morphe.creative-review/1
- task: specific task; invariants: array of explicitly protected decisions.
- atlas_packet: file object pointing to packet/1 JSON. Review gaps separately; schema presence does not establish execution or provenance.
- references: at least two distinct HTTPS hosts; entries id, url, kind (visual_capture), capture (PNG file object), observation, adaptation, limit.
- critical_assets: entries id, state (verified_original or verified_licensed), file, provenance. If assets are unavailable, disclose and stop the visual-readiness gate. Do not classify invented photographs as originals.
- directions: three entries id, html, concept, reading_path, visual_mechanism, tradeoff, reference_ids, renders. Renders desktop and mobile each require capture (PNG, width 1440 or 390), html_sha256, assets_loaded, fonts_loaded, observation.
- pair_reviews: key sorted direction IDs joined with |, value difference and reason_to_preserve_flow, for flagged or inconclusive pairs.
- All observation text is reviewer-attested. The validator checks hashes, PNG chunks/CRC/dimensions, declared flags, reference fields, distinct bytes and static content sequences. It does not decode/compare pixels, verify a source URL's contents, execute a browser, authenticate provenance, measure design quality, or ensure manifest completeness relative to the real task.
- Thresholds route similarity >= .90 and heading similarity >= .80 are provisional heuristics, not empirically calibrated. No originality score or automatic rejection solely on similarity. A missing signal requires review.

## Status
Synthetic unit tests verify contract behavior; human creative outcomes require new prospective experiments. Keep original experiments and evaluations private. No automatic promotion.
