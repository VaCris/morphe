"""Deterministic skills-only extension from the exact beta.3.23 ZIP."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path

VERSION = "0.1.0-beta.3.24"
CONTROL = "4e725e4202285438191aaf2adb2ab6f480bd10d27d9e1ead863897d2d6b13f50"
SKILL = "skills/morphe/SKILL.md"
MANIFEST = ".codex-plugin/plugin.json"
GUIDE = "skills/morphe/references/TASK-MEDIA-PROXIMITY.md"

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
        raise ValueError("unexpected F4.23 control digest")
    with zipfile.ZipFile(io.BytesIO(base)) as z:
        if z.testzip() or len(z.namelist())!=46 or len(set(z.namelist()))!=46:
            raise ValueError("invalid control")
        files={k:z.read(k) for k in z.namelist()}
    for p in ("plugin.json", MANIFEST):
        data=json.loads(files[p])
        assert data["version"]=="0.1.0-beta.3.23"
        data["version"]=VERSION
        files[p]=(json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()
    s=files[SKILL].decode()
    old="v0.1.0-beta.3.23, F4.23 editorial balance"
    assert s.count(old)==1 and s.count("## 2. ATLAS — relevant evidence")==1
    s=s.replace(old,"v"+VERSION+", F4.24 task/media proximity")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence",
        """## 2. ATLAS — relevant evidence

Apply [TASK-MEDIA-PROXIMITY.md](references/TASK-MEDIA-PROXIMITY.md) for substantial visual
direction: verify same-observation control/result evidence and state-dependent
proximity, focal size and accessible focus without sacrificing editorial context.
Preserve EDITORIAL-BALANCE, STATE-COHERENCE and all earlier gates.""").encode()
    files[GUIDE]=Path(__file__).with_name("TASK-MEDIA-PROXIMITY.md").read_bytes()
    files["README.md"]+=f"\n## F4.24 · {VERSION}\nTask/media proximity, focal scale, state-specific budgets and keyboard validation. Import intact ZIP. Independent installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.24\nF4.23 SHA-256 {CONTROL}. TASK-MEDIA-PROXIMITY.md is the cooperative procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
