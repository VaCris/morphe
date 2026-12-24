"""Deterministic beta.3.17 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f416


VERSION="0.1.0-beta.3.17"
CONTROL="7951e9b395ca4bff15d0526f83fdfa818c2d8f61b91752f68aa746810e1f49fa"
GUIDE=REF+"VIEWPORT-EDITORIAL.md"

def candidate_files(base):
    files=build_f416.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.16 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.16, F4.16 evidence retention",
        "v"+VERSION+", F4.17 measured and editorial evidence")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence","""## 2. ATLAS — relevant evidence

Apply [VIEWPORT-EDITORIAL.md](references/VIEWPORT-EDITORIAL.md) first for measured evidence,
tablet scope, task structures, screenshot comparison and editorial review.
It supersedes weaker viewport qualification rules in earlier guides.""").encode()
    files[GUIDE]=Path(__file__).with_name("VIEWPORT-EDITORIAL.md").read_bytes()
    files["README.md"]+=f"\n## F4.17 · {VERSION}\nMeasured viewport validation, tablet scope and editorial review. Import the intact ZIP. Installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.17\nF4.16 digest {CONTROL}. VIEWPORT-EDITORIAL.md documents the decision procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
