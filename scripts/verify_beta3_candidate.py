"""Build and verify beta.3 development artifacts, without publishing or replacing beta.2."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0-beta.3"
OLD_VERSION = "0.1.0-beta.2"
OLD_TGZ_SHA = "3555f63f83794c4327f0b156538009d4da1ce402d228f2b073a66d33524470a0"
OLD_ZIP_SHA = "5d38fbe7697bd3f1af32901b951aa52813c49c90e1f71f4cc8829089539b36fa"
ZIP_NAME = "MORPHE-ChatGPT-v" + VERSION + ".zip"
TGZ_NAME = "morphe-alpha-" + VERSION + ".tgz"
FILES = ("atlas/references.jsonl", "atlas/visual-observations.jsonl", "atlas/patterns.jsonl",
         "atlas/sources.jsonl", "atlas/context.py", "atlas/patterns.py", "atlas/query.py")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def digest(path):
    return sha(path.read_bytes())

def command(*args, env=None, ok=True, error_contains=None, cwd=ROOT):
    result = subprocess.run([str(x) for x in args], cwd=cwd, env=env, text=True,
                            capture_output=True, timeout=120)
    require((result.returncode == 0) == ok, f"unexpected command result: {args[0]}: {result.stderr[-1500:]}")
    if error_contains is not None:
        require(error_contains in result.stderr, "unexpected rejection reason: "+result.stderr[-1200:])
    return result.stdout

def package_members(path, version):
    """Read a package as data; only known fresh regular files are ever extracted."""
    with tarfile.open(path, "r:gz") as z:
        members = z.getmembers()
        names = [x.name for x in members]
        require(len(names) == len(set(names)), "duplicate tar member")
        require(all(x.isfile() and x.name.startswith("package/") and
                    all(p not in ("", ".", "..") for p in x.name.split("/")) for x in members),
                "unexpected tar member type or path")
        require(len(members) <= 100 and sum(x.size for x in members) <= 5_000_000, "unexpected package size")
        data = {x.name.removeprefix("package/"): z.extractfile(x).read() for x in members}
    require("package.json" in data, "missing package manifest")
    manifest = json.loads(data["package.json"])
    require(manifest["version"] == version and manifest["name"] == "morphe-alpha" and manifest["private"] is True,
            "package identity/version/private mismatch")
    require(not manifest.get("dependencies") and not manifest.get("optionalDependencies") and
            not any(k in manifest.get("scripts", {}) for k in ("install", "preinstall", "postinstall", "prepare", "prepack", "postpack")),
            "unexpected install/pack side effects")
    expected = set(manifest["files"]) | {"package.json", "README.md", "README.es.md", "LICENSE"}
    require(set(data) == expected, "tar package differs from explicit file allowlist")
    return data

def write_members(data, directory):
    directory.mkdir()
    for name, value in data.items():
        p = directory / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(value)

def snapshot(directory):
    return {p.relative_to(directory).as_posix(): digest(p) for p in directory.rglob("*") if p.is_file()}

def install(package, project, env, ok=True):
    return command("node", package/"scripts/morphe-alpha.mjs", "install", "--project", project, env=env, ok=ok)

def verify(old_tgz, old_zip, out, revision=None):
    require(digest(old_tgz) == OLD_TGZ_SHA, "published beta.2 tarball checksum mismatch")
    require(digest(old_zip) == OLD_ZIP_SHA, "published beta.2 ZIP checksum mismatch")
    require(revision is None or re.fullmatch("[0-9a-f]{40}", revision), "invalid source revision")
    require(not out.exists() and not out.is_symlink(), "output must be a new directory")
    manifest = json.loads((ROOT/"package.json").read_text())
    require(manifest["version"] == VERSION and manifest["private"] is True, "candidate version not aligned")
    with tempfile.TemporaryDirectory(prefix="morphe-f4-") as temp:
        temp = Path(temp)
        one, two = temp/"a", temp/"b"
        one.mkdir(); two.mkdir()
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE":"1", "XDG_STATE_HOME":str(temp/"state")}
        for directory in (one, two):
            command("npm", "pack", "--pack-destination", directory, "--ignore-scripts", env=env)
            command(sys.executable, "-B", ROOT/"lab/chatgpt/browser-plugin-update/build_f3.py",
                    "--base-zip", old_zip, "--output", directory/ZIP_NAME, env=env)
        for name in (TGZ_NAME, ZIP_NAME):
            require((one/name).read_bytes() == (two/name).read_bytes(), f"non-reproducible bytes: {name}")
        old = package_members(old_tgz, OLD_VERSION)
        new = package_members(one/TGZ_NAME, VERSION)
        require(set(old)==set(new), "package file allowlist changed")
        for name,value in new.items():
            require((ROOT/name).read_bytes()==value, f"packed source mismatch: {name}")
        for name in FILES + ("NOTICE",):
            require(old[name]==new[name], f"historical evidence or notice modified: {name}")
        # Only the exact attribution from NOTICE and filled appendix example may differ.
        prefix = ("MORPHÉ — Adaptive Design Intelligence\n"
                  "Copyright 2026 Bryan Alexander Vidal Crispin (VaCris)\n"
                  "and MORPHÉ contributors.\n\n").encode("utf-8")
        template = b"   Copyright [yyyy] [name of copyright owner]"
        notice = ("   Copyright 2026 Bryan Alexander Vidal Crispin (VaCris)\n"
                  "   and MORPHÉ contributors.").encode("utf-8")
        require(old["LICENSE"].count(template) == 1, "unexpected historic appendix")
        require(new["LICENSE"] == prefix + old["LICENSE"].replace(template, notice, 1),
                "Apache terms or copyright attribution modified")
        with zipfile.ZipFile(one/ZIP_NAME) as z:
            require(z.testzip() is None, "candidate ZIP integrity failure")
            require(len(z.namelist())==19 and len(set(z.namelist()))==19, "candidate ZIP inventory")
            require(json.loads(z.read("plugin.json"))["version"]==VERSION, "candidate plugin version mismatch")
            require(not any(n.endswith((".py",".js",".mjs",".sh")) for n in z.namelist()), "executable in skills-only archive")
        old_package, new_package = temp/"old-package", temp/"new-package"
        write_members(old, old_package); write_members(new, new_package)
        old_project, new_project, rollback = [temp/x for x in ("beta2-project","beta3-project","rollback-project")]
        for path in (old_project,new_project,rollback): path.mkdir()
        install(old_package,old_project,env)
        prior = snapshot(old_project)
        install(new_package,old_project,env,ok=False)
        require(snapshot(old_project)==prior, "candidate overwrote beta.2 installation")
        install(new_package,new_project,env)
        candidate_snapshot=snapshot(new_project)
        install(old_package,new_project,env,ok=False)
        require(snapshot(new_project)==candidate_snapshot, "old installer overwrote candidate")
        install(old_package,rollback,env)
        require(snapshot(rollback)==prior, "rollback fresh install differs from original beta.2")
        old_skill, new_skill, rollback_skill = [p/".agents/skills/morphe-alpha" for p in (old_project,new_project,rollback)]
        require(len(prior)==len(candidate_snapshot), "installed file count differs")
        require(VERSION in (new_skill/"SKILL.md").read_text() and OLD_VERSION in (rollback_skill/"SKILL.md").read_text(), "skill version not aligned")
        # Match exact historical retrieval for the same independently installed inputs.
        args=["--sector","hospitality","--page-type","marketing-homepage","--intent","reserve"]
        for method in ("context.py","patterns.py"):
            extra=["--section","hero"] if method=="patterns.py" else []
            original=json.loads(command(sys.executable,"-B",old_skill/"atlas"/method,*args,*extra,env=env))
            current=json.loads(command(sys.executable,"-B",new_skill/"atlas"/method,*args,*extra,env=env))
            restored=json.loads(command(sys.executable,"-B",rollback_skill/"atlas"/method,*args,*extra,env=env))
            require(original==current==restored, "exact retrieval changed: "+method)
        run=temp/"v8-run";run.mkdir(mode=0o700)
        result=json.loads(command(sys.executable,"-B",new_skill/"core/workflow.py","--run-dir",run,"prepare",
            "--project",new_project,"--compact","--synthesis","--contextual-transfers",*args,
            "--section","hero","--brief","Synthetic candidate rollback test",env=env))
        require(result["protocol_version"]==8 and result["contextual_transfer_review"] is None, "F2 opt-in state not initialized")
        run_before=snapshot(run)
        command(sys.executable,"-B",old_skill/"core/workflow.py","--run-dir",run,"status",env=env,ok=False,error_contains="Unsupported protocol version")
        require(snapshot(run)==run_before, "previous CORE modified candidate state")
        require(digest(old_tgz)==OLD_TGZ_SHA and digest(old_zip)==OLD_ZIP_SHA, "published input bytes changed")
        # Persist only a new deliverable after all checks; no overwrite/installation in user account.
        out.mkdir()
        artifacts={}
        for name in (TGZ_NAME, ZIP_NAME):
            data=(one/name).read_bytes(); (out/name).write_bytes(data)
            artifacts[name]={"sha256":sha(data),"bytes":len(data)}
        (out/"SHA256SUMS").write_text("".join(v["sha256"]+"  "+k+"\n" for k,v in sorted(artifacts.items())))
        receipt={"schema":"morphe.beta3.candidate-validation/1","status":"technical_candidate_checks_passed",
                 "source_revision":revision,"version":VERSION,"published":False,"release_approved":False,
                 "artifacts":artifacts,"baseline":{"tgz_sha256":OLD_TGZ_SHA,"zip_sha256":OLD_ZIP_SHA},
                 "toolchain":{"node":command("node","--version").strip(),"npm":command("npm","--version").strip(),"python":sys.version.split()[0]},
                 "checks":{"pack_repeat_bytes":True,"zip_repeat_bytes":True,"package_allowlist_count":len(new),
                           "installed_file_count":len(candidate_snapshot),"exact_catalog_unchanged":True,
                           "fresh_beta2_rollback_matches":True,"overwrite_refused_both_directions":True,
                           "older_core_refused_v8_without_state_changes":True,"skills_only_zip_paths":19},
                 "not_verified":["independent ChatGPT account import and behavior","human visual review","release promotion"]}
        (out/"MORPHE-beta.3-candidate-validation.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
        return receipt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old-tgz",type=Path,required=True)
    p.add_argument("--old-zip",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--source-revision")
    args=p.parse_args()
    try:
        report=verify(args.old_tgz.resolve(),args.old_zip.resolve(),args.out.absolute(),args.source_revision)
    except (OSError,ValueError,KeyError,subprocess.SubprocessError,tarfile.TarError,zipfile.BadZipFile) as exc:
        p.error(str(exc))
    print("PASS F4 candidate: "+json.dumps(report,sort_keys=True))

if __name__=="__main__":
    main()
