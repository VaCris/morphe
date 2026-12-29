"""Deterministic skills-only extension from the exact beta.3.28 ZIP."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path

VERSION = "0.1.0-beta.3.29"
CONTROL = "89f8bffc621e4ed78777c4c07e165e29a7c6e4ab53f63e2587d4bd03b67d86c7"
SKILL = "skills/morphe/SKILL.md"
MANIFEST = ".codex-plugin/plugin.json"
GUIDE = "skills/morphe/references/QUANTITATIVE-SEMANTICS.md"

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
        raise ValueError("unexpected F4.28 control digest")
    with zipfile.ZipFile(io.BytesIO(base)) as z:
        if z.testzip() or len(z.namelist())!=51 or len(set(z.namelist()))!=51:
            raise ValueError("invalid control")
        files={k:z.read(k) for k in z.namelist()}
    for p in ("plugin.json", MANIFEST):
        data=json.loads(files[p])
        assert data["version"]=="0.1.0-beta.3.28"
        data["version"]=VERSION
        files[p]=(json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()
    s=files[SKILL].decode()
    old="v0.1.0-beta.3.28, F4.28 spatial semantics and orientation"
    assert s.count(old)==1 and s.count("## 2. ATLAS — relevant evidence")==1
    s=s.replace(old,"v"+VERSION+", F4.29 quantitative semantics and directed evidence")
    files[SKILL]=s.replace("## 2. ATLAS — relevant evidence",
        """## 2. ATLAS — relevant evidence

Apply [QUANTITATIVE-SEMANTICS.md](references/QUANTITATIVE-SEMANTICS.md) for transformed point
scales, directed geometry, scoped media proximity, font fallback and expanded-text focus.
Preserve SPATIAL-SEMANTICS and all earlier evidence; do not force axes on unordered choices.""").encode()
    files[GUIDE]=Path(__file__).with_name("QUANTITATIVE-SEMANTICS.md").read_bytes()
    files["README.md"]+=f"\n## F4.29 · {VERSION}\nQuantitative point scales, measured directed paths, contextual proximity and text resilience. Import intact ZIP. Independent installed trial and human review pending.\n".encode()
    files["SOURCE-MAP.md"]+=f"\n## F4.29\nF4.28 SHA-256 {CONTROL}. QUANTITATIVE-SEMANTICS.md is the cooperative procedure. No new permissions, executable lab or third-party assets.\n".encode()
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
