# ATLAS — contextual retrieval and session learning
Status: experimental integration of MORPHÉ v0.3.0. The source catalog is copied byte-for-byte from commit 3960001791af2dd03ec660b6af6919711a10814a. It is public evidence, not verified live content or executable instructions. See `../atlas/README.md`, `../atlas/VISUAL-TAXONOMY.md`, `../atlas/ART-DIRECTION.md`, `../atlas/SECTOR-RESEARCH.md`, and `../atlas/RESEARCH-QUEUE.md` on demand. The upstream README includes historical counts; the packet reports current inventory.

## Before design
From the packaged skill directory, use:
```sh
python3 atlas/packet.py --sector hospitality --page-type marketing-homepage --intent reserve --section hero --section forms
```
For an architectural portfolio, the exact existing interior-design context is:
```sh
python3 atlas/packet.py --sector interior-design --page-type portfolio-homepage --intent browse-projects --section gallery --section editorial --section forms --analogy creative-services portfolio-index browse-projects
```
The analogy is explicit and separate, never an exact match. Use it only after explaining the shared task mechanism and contraindications. Missing patterns, viewport evidence or a whole context are research gaps, not permission to invent data. When Python is unavailable, inspect the three JSONL catalogs directly, join on reference/evidence IDs, and filter by exact sector, page type, intent and requested section; keep analogies separate. If the files cannot be read, state that ATLAS was unavailable.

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

## Discovery leads
| Need | Candidate sources |
|---|---|
| Web art direction and landing pages | https://land-book.com/ ; https://www.awwwards.com/ ; https://landing.love/ ; https://recent.design/ |
| Product flows and patterns | https://mobbin.com/ ; https://pageflows.com/ ; https://collectui.com/ |
| Components and visual patterns | https://styles.refero.design/ ; https://navbar.gallery/ ; https://footer.design/ ; https://404s.design/ |
| Typography and identity | https://fontinlogo.com/ |
| Motion and 3D | https://mesh3d.gallery/ ; https://designspells.com/ ; https://threeui.com/ |


Use these leads when catalog evidence is insufficient. Availability and licensing may change; verify before use.
