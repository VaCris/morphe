"""Deterministic beta.3.7 skill-only ZIP, additive F4.7."""
import argparse,json
from pathlib import Path
import build_f46
from build_f3 import REF,SKILL,archive,sha,table
from visual_retrieval import ROUTES
VERSION="0.1.0-beta.3.7"
CONTROL_SHA256="ed97adefed510445836207fc58690b787b38ca935a2b8b69766e40c8d4d563fe"
NEW=REF+"VISUAL-RETRIEVAL.md"
CHANGED={SKILL,"README.md","SOURCE-MAP.md","plugin.json"}
def candidate_files(base):
    old=build_f46.candidate_files(base)
    if sha(archive(old))!=CONTROL_SHA256: raise ValueError("F4.6 baseline changed")
    files=dict(old)
    def replace(path,a,b):
        t=files[path].decode()
        if t.count(a)!=1:raise ValueError("unexpected baseline "+path)
        files[path]=t.replace(a,b,1).encode()
    m=json.loads(old["plugin.json"]);assert m["version"]==build_f46.VERSION
    m["version"]=VERSION;files["plugin.json"]=(json.dumps(m,ensure_ascii=False,indent=2)+"\n").encode()
    replace(SKILL,"candidate v0.1.0-beta.3.6, F4.6 identity retrieval and diversity revision",f"candidate v{VERSION}, F4.7 visual component retrieval revision")
    replace(SKILL,"## 3. SYNTHESIS","""Read [VISUAL-RETRIEVAL.md](references/VISUAL-RETRIEVAL.md) when section or component visual/state
research is material. Distinguish inspected wide sector examples from generic demos and uninspected
viewports; do not infer reuse rights or quality. Compare semantic/native and custom controls,
including expanded states, accessibility, responsive continuity and actual submitted values.

## 3. SYNTHESIS""")
    guide=(Path(__file__).parent/"f47-guides/VISUAL-RETRIEVAL.md").read_text()
    guide+="\n## Reviewed wide visual routes (2026-12-23)\n\n"+table(("ID","Context","Role","Public visual task","Observed state","URL","Observation","Transfer hypothesis","Limit"),[(rid," / ".join(scope) if scope else "Generic demo",role,task,state,url,obs,transfer,limit) for rid,scope,role,task,state,url,obs,transfer,limit in ROUTES])+"\n"
    files[NEW]=guide.encode()
    files["README.md"]+=(f"\n## F4.7 — {VERSION}\n\nVisual observation routes and component state contracts, separate from source rights and visual approval. Independent installed-runtime and human review pending.\n").encode()
    files["SOURCE-MAP.md"]+=(f"\n## F4.7 provenance\n\nPinned beta.3.6 SHA-256: {CONTROL_SHA256}. New guide generated from visual_retrieval.py; browser observations reviewed 2026-12-23, wide only. No third-party assets, canonical evidence promotion or new dependencies.\n").encode()
    assert set(files)==set(old)|{NEW};assert {k for k in old if old[k]!=files[k]}==CHANGED
    return files
def build(base,output):
    payload=archive(candidate_files(Path(base).read_bytes()))
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("xb") as f:f.write(payload)
    return sha(payload)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--base-zip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();print(build(a.base_zip,a.output))
