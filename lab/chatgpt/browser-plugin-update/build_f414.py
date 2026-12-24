"""Deterministic beta.3.14 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f413
from semantic_research import NOTES
from build_f3 import table


VERSION="0.1.0-beta.3.14"
CONTROL="e09f6af61285ec727e25bee4a6ddff8a3de26e9f95f0bb6f91ac6f54218abed8"
GUIDE=REF+"SEMANTIC-RESEARCH.md"

def candidate_files(base):
    files=build_f413.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.13 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.13, F4.13 audience and interaction research",
        "v"+VERSION+", F4.14 object and unit research")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence","""## 2. ATLAS — relevant evidence

Apply [SEMANTIC-RESEARCH.md](references/SEMANTIC-RESEARCH.md) per region.
Disambiguate object, action and unit. Separate diagrams from verified web states.
Compare selection, correction and return with both keyboard and pointer.""").encode()
    guide=Path(__file__).with_name("SEMANTIC-RESEARCH.md").read_text(encoding="utf-8")
    guide+="\n"+table(("Sector","Page","Decision","Audience","Action","Component","Object","Unit","Source","Observed","Limit"),NOTES)+"\n"
    files[GUIDE]=guide.encode()
    files["README.md"]+=f"\n## F4.14 · {VERSION}\nObject, unit and evidence checks with correction and return budgets. Import the intact ZIP. Installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.14\nF4.13 digest {CONTROL}. SEMANTIC-RESEARCH.md includes public source notes from semantic_research.py. No photos, executable lab or new permissions.\n".encode()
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
