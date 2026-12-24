"""Deterministic F4.2 ChatGPT candidate, immutable F4.1 baseline."""
import argparse,json
from pathlib import Path
import build_f41
from build_f3 import ROOT,REF,SKILL,archive,sha,table
from contextual_geometry import PEERS,PAGE_TOPICS,ALIASES
VERSION="0.1.0-beta.3.2"
CONTROL_SHA256="cb9cc988de2ab59fe4f13e24f28232d0de54a88c56c245850dfea8706194be23"
GUIDES=Path(__file__).with_name("f42-guides")
NEW=frozenset(REF+n for n in ("CONTEXTUAL-IDENTITY.md","GEOMETRY-COMPOSITION.md"))
CHANGED=frozenset((SKILL,"README.md","SOURCE-MAP.md","plugin.json"))
def candidate_files(base):
    old=build_f41.candidate_files(base)
    if sha(archive(old))!=CONTROL_SHA256:raise ValueError("F4.1 baseline changed")
    files=dict(old)
    def replace(path,a,b):
        s=files[path].decode()
        if s.count(a)!=1:raise ValueError("unexpected baseline "+path)
        files[path]=s.replace(a,b,1).encode()
    manifest=json.loads(files["plugin.json"])
    assert manifest["version"]==build_f41.VERSION
    manifest["version"]=VERSION
    files["plugin.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode()
    replace(SKILL,"candidate v0.1.0-beta.3.1, F4.1 design-context revision",f"candidate v{VERSION}, F4.2 contextual geometry revision")
    replace(SKILL,"## 3. SYNTHESIS","""Before section synthesis, use [CONTEXTUAL-IDENTITY.md](references/CONTEXTUAL-IDENTITY.md).
Prioritize sector peers and exact role/task evidence; functional libraries and typography
are distinct fallback lanes. No generic gallery is proof of industry-specific visual fit.

## 3. SYNTHESIS""")
    replace(SKILL,"## 4. IMPLEMENT","""Read [GEOMETRY-COMPOSITION.md](references/GEOMETRY-COMPOSITION.md) before coding.
Compare open grouping against boxed surfaces, justify each structural boundary, visual
background pattern and shape. Do not default to decorative hero/card grids, sharp repeated
panels, or uniformly rounded components. Keep actual data grids and approved brand constraints.
Compare structurally distinct reading paths; color, radius and type alone are insufficient.

## 4. IMPLEMENT""")
    replace(SKILL,"Question unsupported claims","""Inspect actual computed geometry, repeated frames, decorative background patterns,
open alternatives and type in rendered states across devices. Compare with matched controls.
Automated structural and browser diagnostics do not establish independent model behavior,
aesthetic acceptance or absence of untested regressions.

Question unsupported claims""")
    content=(GUIDES/"CONTEXTUAL-IDENTITY.md").read_text()+"\n\n"+table(
      ("Sector","Page type","Intents","Roles","First-party research target","Text scope"),
      [(s,p,", ".join(i),", ".join(r),u,purpose) for s,p,i,r,u,purpose in PEERS])
    content+="\n\n"+table(("Page type","Context topics in order"),[(k,", ".join(v)) for k,v in sorted(PAGE_TOPICS.items())])
    content+="\n\n"+table(("Explicit alias","Normalized target"),sorted(ALIASES.items()))+"\n"
    files[REF+"CONTEXTUAL-IDENTITY.md"]=content.encode()
    files[REF+"GEOMETRY-COMPOSITION.md"]=(GUIDES/"GEOMETRY-COMPOSITION.md").read_bytes()
    files["README.md"]+=("\n## F4.2 — "+VERSION+"\n\nSector-first research targets, role-aware fallback and composition/geometry review; no automatic browser, model-learning or release claim.\n").encode()
    files["SOURCE-MAP.md"]+=("\n## F4.2 provenance\n\nPinned F4.1 SHA-256: "+CONTROL_SHA256+". Research routes are prior textual first-party targets (2026-12-23), not canonical visual records; guides generated from contextual_geometry.py. No executable assets in plugin.\n").encode()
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
