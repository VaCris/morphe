"""Deterministic beta.3.10 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL,table
from build_f48 import encode,MANIFEST
import build_f49
from adaptive_discovery import SEEDS

VERSION="0.1.0-beta.3.10"
CONTROL="17bc4af02d4538e1d6176fa8240b0a1b71301f6fa62da418b238c90a3bf2af06"
GUIDE=REF+"ADAPTIVE-DISCOVERY.md"

def candidate_files(base):
    files=build_f49.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.9 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.9, F4.9 primary research and comparative testing",
        "v"+VERSION+", F4.10 adaptive sector discovery")
    files[SKILL]=s.replace("## 3. SYNTHESIS","""For unknown sectors or uncovered regions apply [ADAPTIVE-DISCOVERY.md](references/ADAPTIVE-DISCOVERY.md).
Use public, scoped first-party research when available. Preserve previous matches, separate text from
observed behavior, compare structural and typographic alternatives and verify small screens independently.

## 3. SYNTHESIS""").encode()
    guide=Path(__file__).with_name("ADAPTIVE-DISCOVERY.md").read_text(encoding="utf-8")
    guide+="\n"+table(("ID","Sector / page / intent","Choice task","URL","Observation","Alternative to test"),
        [(rid," / ".join(scope),*rest) for rid,scope,*rest in SEEDS])+"\n"
    files[GUIDE]=guide.encode()
    files["README.md"]+=f"\n## F4.10 · {VERSION}\nManual sector discovery and comparative mobile review. Import the entire archive including both manifests. Installed and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.10\nF4.9 digest {CONTROL}. ADAPTIVE-DISCOVERY.md combines the authored procedure and four first-party text leads from adaptive_discovery.py. No automatic search or promotion.\n".encode()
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
