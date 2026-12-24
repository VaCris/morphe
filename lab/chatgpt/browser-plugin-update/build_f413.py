"""Deterministic beta.3.13 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f412
from audience_research import LEADS
from build_f3 import table


VERSION="0.1.0-beta.3.13"
CONTROL="fec0b11113a66729c8965441f21136a2ee8594b959f50c291ae8295b662c5607"
GUIDE=REF+"AUDIENCE-RESEARCH.md"

def candidate_files(base):
    files=build_f412.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.12 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.12, F4.12 visual task research",
        "v"+VERSION+", F4.13 audience and interaction research")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence","""## 2. ATLAS — relevant evidence

Before research and again at validation apply [AUDIENCE-RESEARCH.md](references/AUDIENCE-RESEARCH.md).
Confirm the public audience, reject mismatched readers and compare broad and focused results.
Preserve direct paths. Audit reading order, input effort, all type roles and photographic crops separately.""").encode()
    guide=Path(__file__).with_name("AUDIENCE-RESEARCH.md").read_text(encoding="utf-8")
    guide+="\n"+table(("Sector","Object","Decision","Audience","Component","Source","Observed","Limit"),LEADS)+"\n"
    files[GUIDE]=guide.encode()
    files["README.md"]+=f"\n## F4.13 · {VERSION}\nAudience-aware research and action budgets. Import the intact ZIP. Installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.13\nF4.12 digest {CONTROL}. AUDIENCE-RESEARCH.md includes public source notes from audience_research.py. No photos, executable lab or new permissions.\n".encode()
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
