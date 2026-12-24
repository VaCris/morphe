"""Deterministic beta.3.5 ChatGPT candidate from immutable beta.2 via beta.3.4."""
import argparse,json
from pathlib import Path
import build_f44
from build_f3 import REF,SKILL,archive,sha,table
from state_retrieval import ROUTES
VERSION="0.1.0-beta.3.5"
CONTROL_SHA256="e0aa136a40f40280151bb8d31db7ed8aad0d8de767a2a3453151aa02efc58775"
NEW=REF+"STATE-RETRIEVAL.md"
CHANGED={SKILL,"README.md","SOURCE-MAP.md","plugin.json"}
def candidate_files(base):
    old=build_f44.candidate_files(base)
    if sha(archive(old))!=CONTROL_SHA256:raise ValueError("F4.4 baseline changed")
    files=dict(old)
    def replace(path,a,b):
        text=files[path].decode()
        if text.count(a)!=1:raise ValueError("unexpected baseline "+path)
        files[path]=text.replace(a,b,1).encode()
    manifest=json.loads(old["plugin.json"])
    if manifest["version"]!=build_f44.VERSION:raise ValueError("unexpected version")
    manifest["version"]=VERSION
    files["plugin.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode()
    replace(SKILL,"candidate v0.1.0-beta.3.4, F4.4 contextual maturity revision",f"candidate v{VERSION}, F4.5 state retrieval revision")
    replace(SKILL,"## 3. SYNTHESIS","""For sections with interaction or status, consult [STATE-RETRIEVAL.md](references/STATE-RETRIEVAL.md).
Match actual task and state, not simply page or role; distinguish functional guidance from sector evidence.
Keep missing state-specific evidence explicit and verify task continuity and entry/exit states.

## 3. SYNTHESIS""")
    guide=(Path(__file__).parent/"f45-guides/STATE-RETRIEVAL.md").read_text()
    guide+="\n## Reviewed textual state routes (2026-12-23)\n\n"+table(("ID","Context","Role","Task code","States","Kind","URL","Observation / limit"),[(rid," / ".join(scope) if scope else "functional only",r,t,", ".join(states),kind,url,note) for rid,scope,r,t,states,kind,url,note in ROUTES])+"\n"
    files[NEW]=guide.encode()
    files["README.md"]+=(f"\n## F4.5 — {VERSION}\n\nState-specific retrieval, scoped functional guidance and public query facets. Advisory; installed-model review pending.\n").encode()
    files["SOURCE-MAP.md"]+=(f"\n## F4.5 provenance\n\nPinned beta.3.4 SHA-256: {CONTROL_SHA256}. Manual state guide generated from state_retrieval.py; public text reviewed 2026-12-23. No canonical visual/interaction evidence added.\n").encode()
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
