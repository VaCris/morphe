"""Build the skills-only research candidate from the same immutable beta.2."""
import argparse, json
from pathlib import Path
import build_f48
from build_f3 import SKILL, REF, archive, sha, table
from primary_research import REVIEWED, ROUTES, CHECKS, WAI

VERSION = "0.1.0-beta.3.9"
CONTROL = "7835417004c9b12b232a6c524f4de2c7fd1ea38163ae63f1a7441281a2e7b196"
GUIDE = REF+"PRIMARY-RESEARCH.md"

def candidate_files(base):
    files = build_f48.candidate_files(base)
    if sha(archive(files)) != CONTROL:
        raise ValueError("unexpected beta.3.8")
    for path in ("plugin.json",build_f48.MANIFEST):
        data=json.loads(files[path])
        data["version"]=VERSION
        files[path]=build_f48.encode(data)
    skill=files[SKILL].decode().replace("v0.1.0-beta.3.8, F4.8 mobile evidence and workflow continuity",
        "v"+VERSION+", F4.9 primary research and comparative testing")
    files[SKILL]=skill.replace("## 3. SYNTHESIS","""For substantial research and design use [PRIMARY-RESEARCH.md](references/PRIMARY-RESEARCH.md).
Match the actual region, state and task, separate textual support from observed behavior, and test
the most consequential uncertainty in the generated interface before reporting results.

## 3. SYNTHESIS""").encode()
    guide="""# F4.9 · Primary research and counterexamples

1. State a decision that could change the design. Freeze content, critical actions and first-view priorities. For research use only confirmed public descriptors. Do not send queries automatically or include personal values.
2. Match the exact sector, page, intent, role, public visual task and state in the table. Require actual and public state and device to agree. This lane supplies text across narrow, wide or responsive work. It never confirms any viewport, source interaction or asset rights. Leave missing routes empty. Do not treat a pattern as a sector peer.
3. For consequential decisions inspect a relevant first-party source when available and seek a contrasting example or standard. Record URL, date, method, scope, observation, conflicting evidence and transfer decision. Refresh changing facts before use. Discard unresolved placeholders. If only text is available, keep visual questions open.
4. Compare two real alternatives with the same data. For example compare an incident-first view to trend-first under the same failure, or compare a persistent price to a summary after options. Reject any option that loses a working action. Measure focus and visibility after keyboard changes, scroll and cancellation. Inspect the actual product before asserting a working flow.
5. In a multi-sector batch flag repeated structure, typography, controls and media treatment. Preserve intentional brand continuity. Explain which evidence changed the choice, what was rejected and what still needs a real device or human review. Never score aesthetics by counting URLs.

## Reviewed text · """+REVIEWED+"\n\n"
    guide+=table(("ID","Context","Role","Task","State","Kind","URL","Observation","Test or limit"),
        [(key," / ".join(scope),*rest) for key,scope,*rest in ROUTES])
    guide+="\n\n## Cross-cutting checks\n\n"
    for name,slug,check in CHECKS:
        guide+=f"- [{name}]({WAI}WCAG22/Understanding/{slug}.html) · {check}\n"
    files[GUIDE]=guide.encode()
    files["README.md"]+=f"\n## F4.9 · {VERSION}\nManual primary research. Preserve the hidden manifest. Account import and human approval pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.9\nBaseline {CONTROL}. PRIMARY-RESEARCH.md derives from primary_research.py. Seven textual routes and three cross-cutting checks. No external screenshots or runtime code.\n".encode()
    return files

def build(base,output):
    data=archive(candidate_files(Path(base).read_bytes()))
    with Path(output).open("xb") as f:
        f.write(data)
    return sha(data)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--base-zip",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    print(build(a.base_zip,a.output))
