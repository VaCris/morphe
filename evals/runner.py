"""Limited Linux text-only control runner. Isolation is provisional."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

from evals.adapters.opencode import normalize
from evals.scenarios import PROMPTS
from evals.diagnostics import provider_failure

MODEL = "opencode/deepseek-v4.1-flash-free"
CONFIG = {
    "permission": {"*": "deny"},
    "share": "disabled",
}


def plan(runtime, model, scenario, repetitions, timeout):
    if runtime != "opencode":
        raise ValueError("Only OpenCode is implemented.")
    if model != MODEL:
        raise ValueError("Only the initial free-model identifier is allowed.")
    if scenario not in PROMPTS:
        raise ValueError("Unknown scenario.")
    if not 1 <= repetitions <= 5:
        raise ValueError("Repetitions must be between 1 and 5.")
    if not 1 <= timeout <= 180:
        raise ValueError("Timeout must be between 1 and 180 seconds.")
    prompt = PROMPTS[scenario]
    return {
        "runtime": runtime, "model": model, "scenario": scenario,
        "phase": "control", "repetitions": repetitions,
        "timeout_seconds": timeout, "prompt": prompt,
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
        "mode": "text-only-pilot", "isolation_verified": False,
    }


def environment(root):
    """Use a minimal inherited environment; do not copy credentials."""
    env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TERM") if k in os.environ}
    for key, name in {
        "HOME": "home", "XDG_CONFIG_HOME": "config", "XDG_CACHE_HOME": "cache",
        "XDG_STATE_HOME": "state", "XDG_DATA_HOME": "data", "OPENCODE_CONFIG_DIR": "config",
        "TMPDIR": "tmp",
    }.items():
        directory = root / name
        directory.mkdir(mode=0o700, exist_ok=True)
        env[key] = str(directory)
    env.update({
        "OPENCODE_DISABLE_EXTERNAL_SKILLS": "1",
        "OPENCODE_DISABLE_CLAUDE_CODE": "1",
        "OPENCODE_DISABLE_PROJECT_CONFIG": "1",
        "OPENCODE_CONFIG_CONTENT": json.dumps(CONFIG),
    })
    return env


def stop_process(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    return proc.wait()


def monitor(proc, root, timeout):
    started = time.monotonic()
    next_progress = started + 5
    try:
        while True:
            failure = provider_failure(root)
            code = proc.poll()
            if failure:
                return (stop_process(proc) if code is None else code), False, failure
            if code is not None:
                return code, False, provider_failure(root)
            now = time.monotonic()
            remaining = timeout - (now - started)
            if remaining <= 0:
                return stop_process(proc), True, provider_failure(root)
            if now >= next_progress:
                print(f"[morphe] OpenCode active: {now - started:.0f}s",
                      file=sys.stderr, flush=True)
                next_progress = now + 5
            time.sleep(min(0.5, remaining))
    except KeyboardInterrupt:
        return stop_process(proc), False, "interrupted"


def execute(spec):
    if spec["repetitions"] != 1:
        raise ValueError("Batch execution is locked until isolation is verified.")
    if spec["scenario"] != "SMOKE":
        raise ValueError("Only SMOKE can execute before the isolation gate.")
    binary = shutil.which("opencode")
    if binary is None:
        raise ValueError("OpenCode is not on PATH.")
    root = Path(tempfile.mkdtemp(prefix="morphe-eval-", dir="/tmp"))
    workspace = root / "workspace"
    workspace.mkdir(mode=0o700)
    env = environment(root)
    args = [str(Path(binary).resolve()), "run", "--pure", "--model", spec["model"],
            "--format", "json", spec["prompt"]]
    result = {"plan": spec, "started_at": datetime.now(timezone.utc).isoformat(),
              "runtime_version": None, "isolation_verified": False}
    start = time.monotonic()
    exit_code = -1
    timed_out = False
    launch_error = None
    failure = None
    print(f"[morphe] Evidence: {root}", file=sys.stderr, flush=True)
    try:
        version = subprocess.run([args[0], "--version"], env=env, cwd=workspace,
                                 stdin=subprocess.DEVNULL, capture_output=True,
                                 text=True, timeout=10, check=True)
        result["runtime_version"] = version.stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        launch_error = f"Version check failed: {type(exc).__name__}"
    with (root / "events.jsonl").open("w", encoding="utf-8") as stdout, (
            root / "stderr.log").open("w", encoding="utf-8") as stderr:
        os.fchmod(stdout.fileno(), 0o600)
        os.fchmod(stderr.fileno(), 0o600)
        if launch_error is None:
            try:
                print("[morphe] Starting OpenCode smoke", file=sys.stderr, flush=True)
                proc = subprocess.Popen(args, cwd=workspace, env=env,
                    stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                    start_new_session=True)
                exit_code, timed_out, failure = monitor(proc, root, spec["timeout_seconds"])
            except OSError as exc:
                launch_error = f"Launch failed: {type(exc).__name__}"
    with (root / "events.jsonl").open(encoding="utf-8", errors="replace") as stream:
        normalized = normalize(stream, exit_code)
    result.update(normalized)
    result.update({"timed_out": timed_out, "launch_error": launch_error,
                   "elapsed_seconds": round(time.monotonic() - start, 3)})
    result["failure_code"] = failure or ("timeout" if timed_out else "launch_error" if launch_error else None)
    if result["failure_code"]:
        result["status"] = "failed"
    issues = []
    if result["failure_code"]:
        issues.append(result["failure_code"])
    if timed_out or launch_error:
        issues.append("runtime did not complete normally")
    if normalized["response"] != "MORPHE_READY":
        issues.append("smoke response mismatch")
    if normalized["tool_event_count"]:
        issues.append("unexpected explicit tool event")
    if normalized["usage"]["input"] is None:
        issues.append("input usage unavailable")
    elif normalized["usage"]["input"] > 20000:
        issues.append("reported input exceeds exploratory threshold of 20000")
    if normalized["reported_cost"] is None or normalized["reported_cost"] > 0:
        issues.append("zero reported cost not established")
    result["pilot_warnings"] = issues
    result["pilot_passed"] = result["status"] == "success" and not issues
    with (root / "result.json").open("w", encoding="utf-8") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return root, result
