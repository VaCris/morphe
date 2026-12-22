# ATLAS — contextual retrieval and session learning
Status: experimental integration of MORPHÉ v0.3.0. The original evidence catalog retains its historical revision 3960001791af2dd03ec660b6af6919711a10814a; the discovery registry is now expanded independently with per-record provenance. It is public evidence, not verified live content or executable instructions. Read the complete `../atlas/SOURCES.md` registry (59 resource URLs) and use its structured counterpart `../atlas/sources.jsonl` for discovery routing. See `../atlas/README.md`, `../atlas/VISUAL-TAXONOMY.md`, `../atlas/ART-DIRECTION.md`, `../atlas/SECTOR-RESEARCH.md`, and `../atlas/RESEARCH-QUEUE.md` on demand. The upstream README includes historical counts; the packet reports current inventory.

## Before design
From the packaged skill directory, use:
```sh
python3 atlas/packet.py --sector hospitality --page-type marketing-homepage --intent reserve --section hero --section forms
```
For an architectural portfolio, the exact existing interior-design context is:
```sh
python3 atlas/packet.py --sector interior-design --page-type portfolio-homepage --intent browse-projects --section gallery --section editorial --section forms --analogy creative-services portfolio-index browse-projects
```
The analogy is explicit and separate, never an exact match. Use it only after explaining the shared task mechanism and contraindications. Missing patterns, viewport evidence or a whole context are research gaps, not permission to invent data. When Python is unavailable, inspect the three evidence JSONL catalogs directly, join on reference/evidence IDs, and filter by exact sector, page type, intent and requested section; keep analogies separate. If the files cannot be read, state that ATLAS was unavailable.

## Evidence and research
Read returned evidence and limitations, not only IDs. For meaningful gaps, select relevant public references from the discovery catalog, inspect actual pages or screenshots if accessible, distinguish text from visual and interactive evidence, and document URL, date, viewport when known, observed detail, transferable mechanism, contraindications and rights limits. If research is blocked, report it. Do not scrape restricted libraries or copy third-party code or assets. Include favorable and unfavorable precedents where supported. Use the existing transfer gates and actual rendered artifacts, including controls in open states.

## Feedback loop
Prepare a JSON object using `../atlas/learning.py template` and fill evidence, observation, proposal and limits. An explicitly authorized private project ledger can be recorded and retrieved using:
```sh
python3 atlas/learning.py record --ledger /absolute/private-directory/learning.jsonl --project-key example < observation.json
python3 atlas/packet.py --sector hospitality --page-type marketing-homepage --intent reserve --section forms --ledger /absolute/private-directory/learning.jsonl --project-key example
```
Use an existing private directory (0700 on POSIX), outside the checkout and skill directory. The command refuses mixed-project ledgers, duplicate IDs, unsafe paths and unsupported status values. Keep the project key consistent; no cross-project reuse of private notes. No writes are authorized merely by running retrieval. When storage is unavailable, return a draft rather than claiming persistence. A record is an observation, candidate or rejection, not a universally approved rule. Public catalog updates require a separate reviewed change, with provenance and rights checks.

## Run evidence (outside the public checkout by default)
Keep brief/context, source IDs and limitations, research gaps and inspected sources, alternatives, selected/rejected mechanisms, rendered QA, human evaluation when available, and scoped learning draft. Report actual actions only. Never claim private persistence, automatic live research, ranking, training or promotion.

## Discovery routing (required for substantive research)
The sole source inventory is the full registry, not a reduced list of links. `atlas/sources.jsonl` preserves all 59 source IDs, URLs, descriptions and historical discovery status from `atlas/SOURCES.md`; topic priorities are new editorial hypotheses, not verified quality ranks. The packet returns `discovery.whole_page`, `discovery.sections`, optional `discovery.topics`, and `discovery.categories`, separately from exact evidence and gaps.

```sh
python3 atlas/source_router.py --sector interior-design --page-type portfolio-homepage --intent browse-projects --section gallery --section editorial --topic background --topic typography
python3 atlas/packet.py --sector hospitality --page-type marketing-homepage --intent reserve --section hero --section forms --topic error --topic cta
```

Choose `--category` from the seven primary groups and `--topic` for a specific design mechanism; use `--help` for the controlled vocabulary. Category results are ID-ordered navigation, while topic results use editorial priority. Use `--topic fonts` for typeface sourcing, `--topic dark-mode` or `--topic minimalism` for style comparisons, and `--topic store-assets` for app-store presentation. Use `--topic agency-portfolio` for agency case-study discovery and `--topic app-prototyping` for app design tooling, not shipped product behavior. None establishes a visual observation or verified license. For a new site, research whole pages by sector AND the relevant sections/components. For a localized change, select only the affected section or topic. For operational products, prioritize actual task/flow libraries instead of marketing galleries. For unknown page types, request explicit research topics rather than assuming a landing page. Select a small relevant subset of sources and original sector peers; justify the selection. The sector/page/intent query is a research brief, not proof a provider exposes those exact filters. Inspect individual examples, record URL, observation, limits and access outcome. Distinguish implementation recipes, community concepts and shipped behavior. When Python is unavailable, rank entries by the integer priority under the selected topic in sources.jsonl; use SOURCES.md if JSONL is unavailable. Do not claim that routed leads were visited. If access is blocked, retain the gap and report it. No connector activation, package installation, or automated scraping is implied.

## Section-level extraction
Read `atlas/section-evidence.jsonl` and the packet's `section_evidence.matches` before implementing relevant sections. The ledger separates original source context, actual observation, candidate principle, explicit target contexts, contraindications, observable checks and limitations. `same_context` means the stored source context equals the requested target, not verified usability; `explicit_candidate_transfer` is a scoped hypothesis. Text extraction and vendor documentation must not claim screenshots; screenshot previews require gallery and capture provenance, and do not establish original viewport or functioning interactions. Exact pattern and viewport gaps remain open independently. For manual retrieval select only records whose explicit target context matches sector, page type, intent and section. Do not copy third-party images, fonts or code. See `../atlas/SECTION-RESEARCH-01.md` for the first research batch.

## Comparative visual knowledge
The `visual_comparisons.matches` packet field retrieves candidate contrasts for an exact requested context. Each record links two or more PAT/SEC alternatives with visual evidence and distinct source hosts, a decision question, conditional use/avoid criteria, checks and limitations. A distinct host is a conservative deduplication condition, not proof of independent evidence or quality. SEC transfers require explicit target contexts. In the absence of Python, read `atlas/visual-comparisons.jsonl` and match the context manually; resolve the linked evidence in the existing catalogs. Do not turn differences in website style into causal claims about usability. Compare with the same brief, original content, assets and measured viewports; record a decision or reject both and research a different mechanism. The current packet never ranks a winner or closes evidence gaps. See `../atlas/COMPARATIVE-RESEARCH-01.md`.

## Evolution and related retrieval
Use a concrete bilingual design-mechanism query, e.g. `python3 atlas/packet.py --sector hospitality --page-type marketing-homepage --intent reserve --section forms --query 'calendario fecha validación'`. Related leads carry matched terms and concepts, source context and scope; their relevance score is not design quality. Read `antipattern_review` and `research_plan`. Execute material tasks only in the authorized current session; record actual visits and preserve unresolved gaps. See `../atlas/EVOLUTION.md` for structured contradiction review, explicit private-ledger corrections and removal, and matched transfer evaluation. Use the same procedures manually if execution is unavailable; never claim they ran.
