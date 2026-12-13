# ATLAS evolution — ATL-03 to ATL-08
Status: experimental candidate. No model retraining, automatic production promotion, unattended research or claims of visual improvement. Original catalogs and snapshot retained.

## ATL-03: related retrieval
Use packet.py --query for a concrete mechanism or problem. Controlled ES/EN concept groups and lexical overlap produce deterministic leads restricted to requested sections. They preserve context and source URLs, label outside-scope results, and never replace exact evidence. Review the actual record by ID before transfer. No embeddings, learned ranking or semantic accuracy benchmark; lexical relevance is a hypothesis.

## ATL-04: memory of failures
antipattern_review combines exact PAT contraindications, scoped SEC notes, CMP avoid conditions and authorized private antipattern records. It returns their IDs, checks and limitations. Human ratings alone cannot establish why a design failed. The original public transfer guide and evidence ledger remain available, and historical-baseline.json contains a reproducible descriptive R1 summary only. Never treat a specific preference as a universal prohibition.

## ATL-05: in-session research
research_plan turns existing gaps into explicit tasks with relevant registry leads and evidence requirements. The agent follows the plan during a session where browsing is authorized; it starts with a small relevant set, examines concrete sources, records inaccessible/rejected cases, extracts original observations with provenance and retains unresolved visual gaps. No crawler, network execution inside Python or automatic public writes. Research batch 02: on 2026-12-13 the GOV.UK design system error-summary and dates guidance were inspected through public text extraction to address the form knowledge gap. SEC-008/009 record candidate transfers. No screenshot, actual booking, keyboard behavior or viewport test was performed. The error-message page was also read to distinguish service problems from validation. These sources are direct public domain-specific guidance outside the seed registry; they do not alter the registry of 31 platforms.

## ATL-06: persistence lifecycle
An explicitly authorized project-specific ledger stays outside Git with POSIX private permissions. Use learning.py template/validate/record and packet.py --ledger --project-key. Inspect current record digests with:
```sh
python3 atlas/ledger_admin.py inspect --ledger /absolute/private/learning.jsonl --project-key example
```
Correct a record only on explicit authorization, preserving its ID and supplying the full replacement and observed digest:
```sh
python3 atlas/ledger_admin.py correct --ledger /absolute/private/learning.jsonl --project-key example --id RECORD --expected-sha256 DIGEST < corrected.json
```
Remove one record from the active ledger only when authorized:
```sh
python3 atlas/ledger_admin.py forget --ledger /absolute/private/learning.jsonl --project-key example --id RECORD --expected-sha256 DIGEST
```
These use the existing private-path validation and exclusive lock, atomic replacement and optimistic digest check. They do not remove backups or external sources. No implicit private-state creation or publication, and no unsupported security guarantee against an adversarial same-user process.

## ATL-07: contradiction review
Prepare a JSON array of structured claims with id, scope {sector,page_type,intent,section}, decision (same normalized mechanism), condition (same normalized applicability), stance recommend/avoid, evidence (nonempty list of actual evidence IDs or references). Run:
```sh
python3 atlas/evolution.py conflicts < claims.json
```
Opposing stances on an identical scope, decision and condition are flagged needs_review. Different conditions may legitimately produce different recommendations. No automatic natural-language contradiction detection, age-based deprecation, truth determination or promotion. Review source dates, evidence and limitations; record proposed corrections as candidates.

## ATL-08: transfer review
A future fresh experiment must preserve first presented artifact and exact brief, retrieved/applied IDs, gate evidence and human ratings. A genuine matched control and treatment should use same brief, environment (model, tools and budget), evaluator and comparable constraints, with distinct artifact hashes. Do not manufacture either variant.
```sh
python3 atlas/evolution.py transfer-review < pair.json
```
pair.json contains control and treatment objects, each with condition, brief_sha256, artifact_sha256, environment, reviewer (local pseudonym), first_delivery=true, ratings (originality, identity, composition, ux, sector_fit, typography, text_economy, components, 0–10, omit missing), gates (T01–T09, pass/fail/not_tested/not_applicable), retrieved and applied IDs. Applied must be a subset of retrieved; the control must have no ATLAS IDs. No imputation. A gate failure blocks; incomplete ratings or checks remain pending; even a complete matched pair is descriptive and cannot approve a release. For stronger claims, compare independent runs using the original baseline protocol. If no matched control is available, report the single case separately, without invoking the pair evaluator. Historical R1 mean is 2.411 across 7 complete EXP-09–15 first deliveries; no direct matched comparison to this candidate.

## Verification
Twelve local focused unittest methods passed (including negative subcases). Tested new Git blob IDs: evolution.py e588203629df999ff93132a5fbf7b56a57fa90e0; ledger_admin.py a8c80b4e2ffd13ef13ddfa87013da207f29ace15; test_evolution.py 12c980a86d7caa9ed90df89e3b906a170d06b2f2; test_ledger_admin.py fd97db93c03dcf3b5978827d5c81d3f60bd49b94. Existing learning.py and patterns.py matched their published hashes. The local clone and archive download were blocked, but a subsequent read-only GitHub Actions run executed the complete portable suite and real-catalog packet integration assertions: 56 tests passed in 1.535 seconds, Ubuntu 26.04.1, Python 3.14.4, exact commit 43fe1e6ead10bd862759397d5acdc787ffaaa185. See [run 49153290239](https://github.com/VaCris/morphe/actions/runs/49153290239), job 151204878781. This is technical validation, not creative transfer evidence. No native ChatGPT installation, actual persistent user record, visual experiment, human approval or release claimed.

Pre-publication correction: the CLI rejects JSON null in correction mode; this is covered by a regression test so correction cannot silently become removal.
