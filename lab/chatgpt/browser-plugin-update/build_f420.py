"""Deterministic beta.3.20 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f419


VERSION="0.1.0-beta.3.20"
CONTROL="169bfa4b04024f5f49ba2514566be0b7a96d244148266fd78c223e169914c9fd"
GUIDE=REF+"RELEVANCE-RESEARCH.md"

def candidate_files(base):
    files=build_f419.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.19 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.19, F4.19 staged discovery",
        "v"+VERSION+", F4.20 relevance and access")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence","""## 2. ATLAS — relevant evidence

Apply [RELEVANCE-RESEARCH.md](references/RELEVANCE-RESEARCH.md) for inspected
source access, top-three relevance and adaptive fallback. Preserve all earlier
qualification rules.""").encode()
    files[GUIDE]=Path(__file__).with_name("RELEVANCE-RESEARCH.md").read_bytes()
    files["README.md"]+=f"\n## F4.20 · {VERSION}\nReview access, rank relevance and adapt fallback. Import the intact ZIP. Installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.20\nF4.19 digest {CONTROL}. RELEVANCE-RESEARCH.md documents the decision procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
