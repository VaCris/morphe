"""Deterministic F4.3 skills-only archive; reconstruct pinned beta.3.2."""
import argparse,json
from pathlib import Path
import build_f42
from build_f3 import REF,SKILL,archive,sha,table
from art_direction import PURPOSES,TARGETS,ALIASES,MEDIA_ROLES
VERSION="0.1.0-beta.3.3"
CONTROL_SHA256="681c26ddab1bf0384a0dac725b6d6924c2d1ba5c367b2db248bac6d044eae6b5"
NEW=frozenset((REF+"ART-DIRECTION-RESEARCH.md",))
CHANGED=frozenset((SKILL,"README.md","SOURCE-MAP.md","plugin.json"))
def candidate_files(base):
    old=build_f42.candidate_files(base)
    if sha(archive(old))!=CONTROL_SHA256:raise ValueError("F4.2 baseline changed")
    files=dict(old)
    def replace(path,a,b):
        s=files[path].decode()
        if s.count(a)!=1:raise ValueError("unexpected baseline "+path)
        files[path]=s.replace(a,b,1).encode()
    manifest=json.loads(files["plugin.json"])
    if manifest["version"]!=build_f42.VERSION:raise ValueError("wrong version")
    manifest["version"]=VERSION
    files["plugin.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode()
    replace(SKILL,"candidate v0.1.0-beta.3.2, F4.2 contextual geometry revision",f"candidate v{VERSION}, F4.3 contextual art direction revision")
    replace(SKILL,"## 3. SYNTHESIS","""For substantial media-bearing sections, consult [ART-DIRECTION-RESEARCH.md](references/ART-DIRECTION-RESEARCH.md).
Use the explicit media purpose and exact sector/page/task/role research lane; do not infer
photography needs from sector alone. Distinguish first-party text targets from visual evidence,
and adjacent case studies from exact peers. Preserve independent functional section research.

## 3. SYNTHESIS""")
    guide=(Path(__file__).parent/"f43-guides/ART-DIRECTION-RESEARCH.md").read_text()
    guide+="\nEligible media-bearing roles: "+", ".join(sorted(MEDIA_ROLES))+".\n\n"
    guide+=table(("Media purpose","Subject","Detail","Composition alternatives"),[(k,*v) for k,v in PURPOSES.items()])
    guide+="\n\n"+table(("Sector","Page","Intent","Roles","Purpose","URL","Research question","Kind"),[(s,p,i,", ".join(r),m,u,q,t) for s,p,i,r,m,u,q,t in TARGETS])
    guide+="\n\n"+table(("Alias","Normalized"),sorted(ALIASES.items()))+"\n"
    files[next(iter(NEW))]=guide.encode()
    files["README.md"]+=(f"\n## F4.3 — {VERSION}\n\nOpt-in media purpose and art-direction research; no source crawl, asset reuse or quality claim.\n").encode()
    files["SOURCE-MAP.md"]+=(f"\n## F4.3 provenance\n\nPinned beta.3.2 SHA-256: {CONTROL_SHA256}. First-party textual targets reviewed 2026-12-23; generated from art_direction.py. No new canonical observations.\n").encode()
    assert set(files)==set(old)|NEW
    assert {k for k in old if old[k]!=files[k]}==CHANGED
    return files
def build(base,output):
    payload=archive(candidate_files(Path(base).read_bytes()))
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("xb") as f:f.write(payload)
    return sha(payload)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-zip",required=True,type=Path);p.add_argument("--output",required=True,type=Path)
    a=p.parse_args();print(build(a.base_zip,a.output))
