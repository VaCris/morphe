"""Deterministic beta.3.16 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f415


VERSION="0.1.0-beta.3.16"
CONTROL="eb12c7152e91239add86b6900496e327d66d06830f03183bf88b784782d0b324"
GUIDE=REF+"EVIDENCE-RESEARCH.md"

def candidate_files(base):
    files=build_f415.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.15 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.15, F4.15 spatial research",
        "v"+VERSION+", F4.16 evidence retention")
    s=s.replace("Its retry supersedes earlier retries.","Use the F4.16 retry rule below.")
    files[SKILL]=s.replace("Use the F4.16 retry rule below.","""Apply
[EVIDENCE-RESEARCH.md](references/EVIDENCE-RESEARCH.md) for all retries, evidence retention,
task-specific controls, desktop balance and editorial photography.""").encode()
    files[GUIDE]=Path(__file__).with_name("EVIDENCE-RESEARCH.md").read_bytes()
    files["README.md"]+=f"\n## F4.16 · {VERSION}\nEvidence retention, component selection and editorial framing. Import the intact ZIP. Installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.16\nF4.15 digest {CONTROL}. EVIDENCE-RESEARCH.md documents the decision procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
