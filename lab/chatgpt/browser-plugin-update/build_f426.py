"""Deterministic skills-only extension from the exact beta.3.25 ZIP."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path

VERSION = "0.1.0-beta.3.26"
CONTROL = "cb6e0d04306622a74c6dbd13d0b3f9b99bb9dfeedf6dd92253836dd0702c0f1f"
SKILL = "skills/morphe/SKILL.md"
MANIFEST = ".codex-plugin/plugin.json"
GUIDE = "skills/morphe/references/VISUAL-INTEGRITY.md"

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
        raise ValueError("unexpected F4.25 control digest")
    with zipfile.ZipFile(io.BytesIO(base)) as z:
        if z.testzip() or len(z.namelist())!=48 or len(set(z.namelist()))!=48:
            raise ValueError("invalid control")
        files={k:z.read(k) for k in z.namelist()}
    for p in ("plugin.json", MANIFEST):
        data=json.loads(files[p])
        assert data["version"]=="0.1.0-beta.3.25"
        data["version"]=VERSION
        files[p]=(json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()
    s=files[SKILL].decode()
    old="v0.1.0-beta.3.25, F4.25 end-to-end task continuity"
    assert s.count(old)==1 and s.count("## 2. ATLAS — relevant evidence")==1
    s=s.replace(old,"v"+VERSION+", F4.26 visual integrity and recovery")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence",
        """## 2. ATLAS — relevant evidence

Apply [VISUAL-INTEGRITY.md](references/VISUAL-INTEGRITY.md) for substantial visual
direction: protect focal footprint and multiple subjects, verify full focus and recovery,
and measure complete journeys from actual offsets. Preserve TASK-CONTINUITY and all earlier gates.""").encode()
    files[GUIDE]=Path(__file__).with_name("VISUAL-INTEGRITY.md").read_bytes()
    files["README.md"]+=f"\n## F4.26 · {VERSION}\nRelative focal footprint, multi-subject crop, complete focus and error recovery. Import intact ZIP. Independent installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.26\nF4.25 SHA-256 {CONTROL}. VISUAL-INTEGRITY.md is the cooperative procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
