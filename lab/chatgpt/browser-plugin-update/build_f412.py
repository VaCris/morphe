"""Deterministic beta.3.12 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f411
from task_research import OBSERVATIONS
from build_f3 import table


VERSION="0.1.0-beta.3.12"
CONTROL="8cebfe0a3f970b89f2bb49d4b9519586cbcb4af9edad90c6c4766c4e18808908"
GUIDE=REF+"TASK-RESEARCH.md"

def candidate_files(base):
    files=build_f411.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.11 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.11, F4.11 component discovery",
        "v"+VERSION+", F4.12 visual task research")
    files[SKILL]=s.replace("## 3. SYNTHESIS","""Before choosing structure, apply [TASK-RESEARCH.md](references/TASK-RESEARCH.md).
Inspect real task evidence when available. Distinguish document, viewport and action evidence.
Compare the rendered reading order, controls and detail states. Preserve essential actions.

## 3. SYNTHESIS""").encode()
    guide=Path(__file__).with_name("TASK-RESEARCH.md").read_text(encoding="utf-8")
    guide+="\n"+table(("ID","Task key","Source","Method","Observed","Proposed transfer"),
        [(rid," / ".join(key),*rest) for rid,key,*rest in OBSERVATIONS])+"\n"
    files[GUIDE]=guide.encode()
    files["README.md"]+=f"\n## F4.12 · {VERSION}\nVisual task research and structural review. Import the intact ZIP. Installation and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.12\nF4.11 digest {CONTROL}. TASK-RESEARCH.md includes authors’ observations from task_research.py. No third-party captures, executable lab or new permissions.\n".encode()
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
