"""Deterministic beta.3.18 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f417


VERSION="0.1.0-beta.3.18"
CONTROL="105c33512276fdc15245d171becf84bb242b0f0a0e89917dc38840dc9f559d9e"
GUIDE=REF+"CONTEXTUAL-PRECISION.md"

def candidate_files(base):
    files=build_f417.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.17 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.17, F4.17 measured and editorial evidence",
        "v"+VERSION+", F4.18 contextual precision")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence","""## 2. ATLAS — relevant evidence

Apply [CONTEXTUAL-PRECISION.md](references/CONTEXTUAL-PRECISION.md) for state-specific
retry, tablet orientation, layered similarity, accessibility and photography.
Use its stricter evidence rules before earlier visual guides.""").encode()
    files[GUIDE]=Path(__file__).with_name("CONTEXTUAL-PRECISION.md").read_bytes()
    files["README.md"]+=f"\n## F4.18 · {VERSION}\nState-specific retrieval, tablet orientation, similarity and access. Import the intact ZIP. Installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.18\nF4.17 digest {CONTROL}. CONTEXTUAL-PRECISION.md documents the decision procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
