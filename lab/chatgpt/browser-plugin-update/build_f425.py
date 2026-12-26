"""Deterministic skills-only extension from the exact beta.3.24 ZIP."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path

VERSION = "0.1.0-beta.3.25"
CONTROL = "9bbf22e1d8d7ca172692a9abefa9c94b27fb8672e0bccea62d360b239e9e99eb"
SKILL = "skills/morphe/SKILL.md"
MANIFEST = ".codex-plugin/plugin.json"
GUIDE = "skills/morphe/references/TASK-CONTINUITY.md"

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
        raise ValueError("unexpected F4.24 control digest")
    with zipfile.ZipFile(io.BytesIO(base)) as z:
        if z.testzip() or len(z.namelist())!=47 or len(set(z.namelist()))!=47:
            raise ValueError("invalid control")
        files={k:z.read(k) for k in z.namelist()}
    for p in ("plugin.json", MANIFEST):
        data=json.loads(files[p])
        assert data["version"]=="0.1.0-beta.3.24"
        data["version"]=VERSION
        files[p]=(json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()
    s=files[SKILL].decode()
    old="v0.1.0-beta.3.24, F4.24 task/media proximity"
    assert s.count(old)==1 and s.count("## 2. ATLAS — relevant evidence")==1
    s=s.replace(old,"v"+VERSION+", F4.25 end-to-end task continuity")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence",
        """## 2. ATLAS — relevant evidence

Apply [TASK-CONTINUITY.md](references/TASK-CONTINUITY.md) for substantial visual
direction: verify the entire scoped task, actual scroll, focal proportions and long-text resilience.
Preserve TASK-MEDIA-PROXIMITY and all earlier evidence gates.""").encode()
    files[GUIDE]=Path(__file__).with_name("TASK-CONTINUITY.md").read_bytes()
    files["README.md"]+=f"\n## F4.25 · {VERSION}\nFull journey continuity, focal proportions, editorial spacing and long-text validation. Import intact ZIP. Independent installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.25\nF4.24 SHA-256 {CONTROL}. TASK-CONTINUITY.md is the cooperative procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
