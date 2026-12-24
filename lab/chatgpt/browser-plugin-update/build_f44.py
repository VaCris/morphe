"""Deterministic F4.4 skills-only archive from immutable beta.2 via beta.3.3.2."""
import argparse,json
from pathlib import Path
import build_f43_license
from build_f3 import REF,SKILL,archive,sha,table
from contextual_maturity import TARGETS
VERSION="0.1.0-beta.3.4"
CONTROL_SHA256="d80932da5c56fe7a4fa5ac63b448d7e509da3103c482901b8129aa8053f5673e"
NEW=REF+"CONTEXTUAL-MATURITY.md"
CHANGED={SKILL,"README.md","SOURCE-MAP.md","plugin.json"}
def candidate_files(base):
    old=build_f43_license.candidate_files(base)
    if sha(archive(old))!=CONTROL_SHA256:raise ValueError("F4.3.2 baseline changed")
    files=dict(old)
    def replace(path,a,b):
        text=files[path].decode()
        if text.count(a)!=1:raise ValueError("unexpected baseline "+path)
        files[path]=text.replace(a,b,1).encode()
    manifest=json.loads(old["plugin.json"])
    assert manifest["version"]==build_f43_license.VERSION
    manifest["version"]=VERSION
    files["plugin.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode()
    replace(SKILL,"candidate v0.1.0-beta.3.3.2, F4.3 contextual art direction revision",f"candidate v{VERSION}, F4.4 contextual maturity revision")
    replace(SKILL,"## 3. SYNTHESIS","""For substantial designs consult [CONTEXTUAL-MATURITY.md](references/CONTEXTUAL-MATURITY.md).
Keep exact page text targets separate from verified visual and interaction evidence.
Use explicit public descriptors for external queries, independent section evidence and a shared
identity contract with narrow/wide plans; never claim actual-model or aesthetic approval from fixtures.

## 3. SYNTHESIS""")
    guide=(Path(__file__).parent/"f44-guides/CONTEXTUAL-MATURITY.md").read_text()
    guide+="\n## Reviewed public textual targets (2026-12-23)\n\n"+table(("Sector","Page","Intent","Roles","URL","Kind","Question"),[(s,p,i,", ".join(r),u,k,q) for s,p,i,r,u,k,q in TARGETS])+"\n"
    files[NEW]=guide.encode()
    files["README.md"]+=(f"\n## F4.4 — {VERSION}\n\nPer-section contextual evidence, responsive art direction and identity continuity. Structural advisory; independent review pending.\n").encode()
    files["SOURCE-MAP.md"]+=(f"\n## F4.4 provenance\n\nPinned beta.3.3.2 SHA-256: {CONTROL_SHA256}. Manual guide generated from contextual_maturity.py; public text targets reviewed 2026-12-23. No new canonical visual evidence.\n").encode()
    assert set(files)==set(old)|{NEW}
    assert {k for k in old if old[k]!=files[k]}==CHANGED
    return files
def build(base,output):
    payload=archive(candidate_files(Path(base).read_bytes()))
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("xb") as f:f.write(payload)
    return sha(payload)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--base-zip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    print(build(a.base_zip,a.output))
