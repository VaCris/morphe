"""Reproducible beta.3.6 ChatGPT ZIP, additive F4.6."""
import argparse,json
from pathlib import Path
import build_f45
from build_f3 import REF,SKILL,archive,sha,table
from identity_retrieval import ROUTES
VERSION="0.1.0-beta.3.6"
CONTROL_SHA256="dd7a82b0d9df969bb161f48580cbfded4d0008f259cd2c72d38a7291336791a9"
NEW=REF+"IDENTITY-DIVERSITY.md"
CHANGED={SKILL,"README.md","SOURCE-MAP.md","plugin.json"}
def candidate_files(base):
    old=build_f45.candidate_files(base)
    if sha(archive(old))!=CONTROL_SHA256:raise ValueError("F4.5 baseline changed")
    files=dict(old)
    def replace(path,a,b):
        t=files[path].decode()
        if t.count(a)!=1:raise ValueError("unexpected baseline "+path)
        files[path]=t.replace(a,b,1).encode()
    m=json.loads(old["plugin.json"]);assert m["version"]==build_f45.VERSION
    m["version"]=VERSION;files["plugin.json"]=(json.dumps(m,ensure_ascii=False,indent=2)+"\n").encode()
    replace(SKILL,"candidate v0.1.0-beta.3.5, F4.5 state retrieval revision",f"candidate v{VERSION}, F4.6 identity retrieval and diversity revision")
    replace(SKILL,"## 3. SYNTHESIS","""For substantial new designs, consult [IDENTITY-DIVERSITY.md](references/IDENTITY-DIVERSITY.md).
Use the scoped identity cues separately from page, media and state evidence. Compare structurally
different directions with matched content and task; shared fonts and justified surfaces are valid.
Keep first-content visibility, real interaction checks and independent installed-model review separate.

## 3. SYNTHESIS""")
    guide=(Path(__file__).parent/"f46-guides/IDENTITY-DIVERSITY.md").read_text()
    guide+="\n## Identity/section text routes (reviewed 2026-12-23)\n\n"+table(("ID","Context","Role","Public task code","Kind","URL","Observation / limit"),[(rid," / ".join(scope),role,task,kind,url,note) for rid,scope,role,task,kind,url,note in ROUTES])+"\n"
    files[NEW]=guide.encode()
    files["README.md"]+=(f"\n## F4.6 — {VERSION}\n\nIdentity context, structured alternatives, first-content visibility and matched fixture validation. Independent model and human review pending.\n").encode()
    files["SOURCE-MAP.md"]+=(f"\n## F4.6 provenance\n\nPinned beta.3.5 SHA-256: {CONTROL_SHA256}. Identity guide generated from identity_retrieval.py; public text reviewed 2026-12-23. No new canonical visual or interaction evidence.\n").encode()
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
