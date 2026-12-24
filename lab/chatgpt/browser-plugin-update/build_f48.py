"""Reproducible F4.8 import ZIP. No runtime code in the plugin."""
import argparse
import json
from pathlib import Path
from build_f3 import archive, sha, REF, SKILL, table
import build_f47
from mobile_retrieval import MOBILE

VERSION = "0.1.0-beta.3.8"
CONTROL = "63006890539374aa5d829fcb14e4e49100b2f0466aa6634c7302015fa3e9dae1"
GUIDE = REF + "MOBILE-CONTINUITY.md"
MANIFEST = ".codex-plugin/plugin.json"

def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()

def candidate_files(base):
    files = build_f47.candidate_files(base)
    if sha(archive(files)) != CONTROL:
        raise ValueError("F4.7 drift")
    plugin = json.loads(files["plugin.json"])
    plugin["version"] = VERSION
    files["plugin.json"] = encode(plugin)
    files[MANIFEST] = encode(dict(interface=plugin["extensions"]["com.openai"]["interface"],
        **{k: plugin[k] for k in ("name","version","description","author","keywords","homepage","repository","license")},
        skills="./skills"))
    skill = files[SKILL].decode()
    skill = skill.replace("v0.1.0-beta.3.7, F4.7 visual component retrieval revision",
                          "v" + VERSION + ", F4.8 mobile evidence and workflow continuity")
    files[SKILL] = skill.replace("## 3. SYNTHESIS", """Before substantial synthesis or redesign, use [MOBILE-CONTINUITY.md](references/MOBILE-CONTINUITY.md).
Keep narrow local observations separate from external evidence. Preserve required flows and first-view
priorities. Compare real reading orders under matched content and retest critical actions after layout changes.

## 3. SYNTHESIS""").encode()
    guide = Path(__file__).with_name("MOBILE-CONTINUITY.md").read_text(encoding="utf-8")
    guide += "\n" + table(("ID","Context","Role","Public task","State","Local case","Width px","Observed","Check"),
        [(key," / ".join(scope),role,task,state,source,str(width),note,check)
         for key,scope,role,task,state,source,width,note,check in MOBILE]) + "\n"
    files[GUIDE] = guide.encode()
    files["README.md"] += ("\n## F4.8 · " + VERSION + "\nImport the entire ZIP with both manifests. Narrow synthetic observations are advisory. Runtime acceptance and human review pending.\n").encode()
    files["SOURCE-MAP.md"] += ("\n## F4.8\nF4.7 control SHA-256 " + CONTROL +
        ". MOBILE-CONTINUITY.md combines the authored guide with mobile_retrieval.py local rows. No third-party assets or canonical promotions. Both manifests derive from plugin.json.\n").encode()
    return files

def build(base, output):
    payload = archive(candidate_files(Path(base).read_bytes()))
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as handle:
        handle.write(payload)
    return sha(payload)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-zip", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(build(args.base_zip, args.output))
