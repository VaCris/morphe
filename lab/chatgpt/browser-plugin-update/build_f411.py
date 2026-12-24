"""Deterministic beta.3.11 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f410


VERSION="0.1.0-beta.3.11"
CONTROL="5dad159d45d4115a75604067e438a24e958dc7430f93836508e1a845ffe53445"
GUIDE=REF+"COMPONENT-DISCOVERY.md"

def candidate_files(base):
    files=build_f410.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.10 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.10, F4.10 adaptive sector discovery",
        "v"+VERSION+", F4.11 component discovery")
    files[SKILL]=s.replace("## 3. SYNTHESIS","""Apply [COMPONENT-DISCOVERY.md](references/COMPONENT-DISCOVERY.md) before synthesis.
Retain the sector in every query, independently check each component and preserve critical facts.
Compare control and detail patterns across the batch. Separate inspected views from text.

## 3. SYNTHESIS""").encode()
    files[GUIDE]=Path(__file__).with_name("COMPONENT-DISCOVERY.md").read_bytes()
    files["README.md"]+=f"\n## F4.11 · {VERSION}\nComponent discovery and review. Import the intact ZIP. Human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.11\nF4.10 digest {CONTROL}. COMPONENT-DISCOVERY.md adds the manual procedure. No executable lab or external assets included.\n".encode()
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
