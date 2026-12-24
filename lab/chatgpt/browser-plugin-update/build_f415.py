"""Deterministic beta.3.15 skills-only archive."""
import argparse,json
from pathlib import Path
from build_f3 import archive,sha,REF,SKILL
from build_f48 import encode,MANIFEST
import build_f414


VERSION="0.1.0-beta.3.15"
CONTROL="16e3284f29b4cd8eeed30a0a7b95cd3eeafe4b97428b1443756b5bb78cae06b3"
GUIDE=REF+"SPATIAL-RESEARCH.md"

def candidate_files(base):
    files=build_f414.candidate_files(base)
    if sha(archive(files))!=CONTROL:
        raise ValueError("unexpected F4.14 baseline")
    for p in ("plugin.json",MANIFEST):
        data=json.loads(files[p])
        data["version"]=VERSION
        files[p]=encode(data)
    s=files[SKILL].decode().replace("v0.1.0-beta.3.14, F4.14 object and unit research",
        "v"+VERSION+", F4.15 spatial research")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence","""## 2. ATLAS — relevant evidence

Use [SPATIAL-RESEARCH.md](references/SPATIAL-RESEARCH.md) for sector-bound retries,
observed states, medium selection and mobile composition. Its retry supersedes earlier retries.""").encode()
    files[GUIDE]=Path(__file__).with_name("SPATIAL-RESEARCH.md").read_bytes()
    files["README.md"]+=f"\n## F4.15 · {VERSION}\nScoped retries, visual evidence and mobile comparisons. Import the intact ZIP. Installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.15\nF4.14 digest {CONTROL}. SPATIAL-RESEARCH.md contains the public conversion observation. No new permissions, executable lab or third-party assets.\n".encode()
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
