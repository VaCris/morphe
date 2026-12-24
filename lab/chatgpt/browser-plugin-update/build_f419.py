"""Deterministic beta.3.19 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f418


VERSION="0.1.0-beta.3.19"
CONTROL="e462773db8603fe20130dc704e83c78314c4ff88ff6d93d7aca5c99c65402392"
GUIDE=REF+"STAGED-DISCOVERY.md"

def candidate_files(base):
    files=build_f418.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.18 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.18, F4.18 contextual precision",
        "v"+VERSION+", F4.19 staged discovery")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence","""## 2. ATLAS — relevant evidence

Apply [STAGED-DISCOVERY.md](references/STAGED-DISCOVERY.md) for fact/state
search, bounded reformulation and differentiated composition. Preserve the
qualification rules of CONTEXTUAL-PRECISION.md.""").encode()
    files[GUIDE]=Path(__file__).with_name("STAGED-DISCOVERY.md").read_bytes()
    files["README.md"]+=f"\n## F4.19 · {VERSION}\nSeparate fact/state acquisition, bounded specialist retry and composition. Import the intact ZIP. Installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.19\nF4.18 digest {CONTROL}. STAGED-DISCOVERY.md documents the decision procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
