"""Detect the observed provider failure without exposing private logs."""
from pathlib import Path


def provider_failure(root):
    log = Path(root) / "data" / "opencode" / "log" / "opencode.log"
    try:
        with log.open("rb") as stream:
            stream.seek(0, 2)
            stream.seek(max(0, stream.tell() - 65536))
            tail = stream.read().decode("utf-8", errors="replace")
    except OSError:
        return None
    for line in tail.splitlines():
        if ('level=ERROR' in line and 'message="stream error"' in line
                and 'AI_APICallError: Free usage limit reached.' in line):
            return "free_quota_exhausted"
    return None
