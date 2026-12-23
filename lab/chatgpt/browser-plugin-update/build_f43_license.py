"""Rebuild the immutable F4.3 archive with its explicit copyright attribution."""
import argparse
import json
from pathlib import Path
import build_f43
from build_f3 import ROOT, SKILL, archive, sha

VERSION = "0.1.0-beta.3.3.2"
CONTROL_SHA256 = "b30d6cdb78dfcc07ad940bc4881487c438fab81b46e98ed3db7c6dac40a4553f"
PREFIX = ("MORPHÉ — Adaptive Design Intelligence\n"
          "Copyright 2026 Bryan Alexander Vidal Crispin (VaCris)\n"
          "and MORPHÉ contributors.\n\n").encode("utf-8")
APPENDIX_TEMPLATE = b"   Copyright [yyyy] [name of copyright owner]"
APPENDIX_NOTICE = ("   Copyright 2026 Bryan Alexander Vidal Crispin (VaCris)\n"
                   "   and MORPHÉ contributors.").encode("utf-8")
CHANGED = frozenset(("LICENSE", "plugin.json", SKILL))

def candidate_files(base):
    old = build_f43.candidate_files(base)
    if sha(archive(old)) != CONTROL_SHA256:
        raise ValueError("F4.3 baseline changed")
    files = dict(old)
    if old["LICENSE"].count(APPENDIX_TEMPLATE) != 1:
        raise ValueError("unexpected Apache appendix template")
    license_bytes = PREFIX + old["LICENSE"].replace(APPENDIX_TEMPLATE, APPENDIX_NOTICE, 1)
    if (ROOT / "LICENSE").read_bytes() != license_bytes or PREFIX.split(b"\n", 1)[1].rstrip() not in old["NOTICE"]:
        raise ValueError("unexpected root license or notice attribution")
    files["LICENSE"] = license_bytes
    manifest = json.loads(old["plugin.json"])
    if manifest["version"] != build_f43.VERSION:
        raise ValueError("unexpected manifest")
    manifest["version"] = VERSION
    files["plugin.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    old_version = ("candidate v" + build_f43.VERSION + ",").encode()
    if old[SKILL].count(old_version) != 1:
        raise ValueError("unexpected skill version")
    files[SKILL] = old[SKILL].replace(old_version, ("candidate v" + VERSION + ",").encode(), 1)
    if set(files) != set(old) or {k for k in old if old[k] != files[k]} != CHANGED:
        raise ValueError("unexpected archive changes")
    return files

def build(base, output):
    payload = archive(candidate_files(Path(base).read_bytes()))
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as f:
        f.write(payload)
    return sha(payload)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-zip", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    print(build(a.base_zip, a.output))
