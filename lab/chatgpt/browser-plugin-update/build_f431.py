"""Deterministic skills-only extension from the exact beta.3.30 ZIP."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path

VERSION = "0.1.0-beta.3.31"
CONTROL = "32918d842f793ca5189bd6b56397687bd74c3f548fa9b3b6db519c95bede390f"
SKILL = "skills/morphe/SKILL.md"
MANIFEST = ".codex-plugin/plugin.json"
GUIDE = "skills/morphe/references/LOCALIZED-CONTINUITY.md"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def archive(files):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_STORED) as z:
        for path,data in sorted(files.items()):
            info=zipfile.ZipInfo(path,(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,data)
    return stream.getvalue()

def candidate_files(base):
    if sha(base)!=CONTROL:
        raise ValueError("unexpected F4.30 control digest")
    with zipfile.ZipFile(io.BytesIO(base)) as z:
        if z.testzip() or len(z.namelist())!=53 or len(set(z.namelist()))!=53:
            raise ValueError("invalid control")
        files={k:z.read(k) for k in z.namelist()}
    for p in ("plugin.json", MANIFEST):
        data=json.loads(files[p])
        assert data["version"]=="0.1.0-beta.3.30"
        data["version"]=VERSION
        files[p]=(json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()
    s=files[SKILL].decode()
    old="v0.1.0-beta.3.30, F4.30 contextual linkage and complex state evidence"
    assert s.count(old)==1 and s.count("## 2. ATLAS — relevant evidence")==1
    s=s.replace(old,"v"+VERSION+", F4.31 localized continuity and scoped evidence")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence",
        """## 2. ATLAS — relevant evidence

Apply [LOCALIZED-CONTINUITY.md](references/LOCALIZED-CONTINUITY.md) for explicit locale profiles, actual glyph fallback, compact journeys, painted-image regions and scoped evidence.
Preserve CONTEXTUAL-LINKAGE, QUANTITATIVE-SEMANTICS and every earlier gate; do not change ranking.""").encode()
    files[GUIDE]=Path(__file__).with_name("LOCALIZED-CONTINUITY.md").read_bytes()
    files["README.md"]+=f"\n## F4.31 · {VERSION}\nLocalized continuity, measured fallback, compact journeys, photo regions and scoped evidence. Import intact ZIP. Independent installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.31\nF4.30 SHA-256 {CONTROL}. LOCALIZED-CONTINUITY.md is the cooperative procedure. No new permissions, executable lab or third-party assets.\n".encode()
    return files

def build(base, output):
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

