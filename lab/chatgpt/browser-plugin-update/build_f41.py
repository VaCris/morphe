"""Build the isolated F4.1 ChatGPT candidate from the pinned published beta.2 ZIP."""
import argparse
import json
from pathlib import Path
import build_f3
from build_f3 import ROOT, REF, SKILL, sha, archive, table
from source_router import load_sources
from section_context import ROLES, EXCLUSIVE, SECTOR_TERMS, role_leads, validate_rules

VERSION = "0.1.0-beta.3.1"
CONTROL_SHA256 = "96e2fa85202d9da32c5c0e371ac9dcb2c74999a84dea0ec0c8329e89fbc30f89"
GUIDES = Path(__file__).with_name("f41-guides")
NEW = frozenset(REF + n for n in ("ATLAS-SECTION-RESEARCH.md", "IDENTITY-PREFLIGHT.md", "F41-VISUAL-LAB.md"))
CHANGED = frozenset((SKILL, "README.md", "SOURCE-MAP.md", "plugin.json"))
def section_guide(records):
    validate_rules(records)
    rows = []
    for role, (section, primary, support, cats, vocab) in ROLES.items():
        rows.append((role, section or "-", ", ".join(primary), ", ".join(support) or "-", ", ".join(cats), vocab,
                     ", ".join(r["id"] for r in role_leads(records, role))))
    return (GUIDES / "ATLAS-SECTION-RESEARCH.md").read_text() + "\n\n## Role lookup (generated)\n" + table(
        ("Role","Legacy section","Primary topics","Supporting topics","Allowed categories","Research vocabulary","Starting leads"),
        rows) + "\n\n## Exclusive narrow leads\n" + table(("Source","Only eligible role"), sorted(EXCLUSIVE.items())) + (
        "\n\n## Sector research vocabulary (not design presets)\n" + table(("Normalized sector","Search terms"), sorted(SECTOR_TERMS.items())) + "\n")
def candidate_files(base):
    control = build_f3.candidate_files(base)
    if sha(archive(control)) != CONTROL_SHA256:
        raise ValueError("beta.3 control differs; do not silently adapt a changed baseline")
    files = dict(control)
    def replace(path, old, new):
        s = files[path].decode()
        if s.count(old) != 1:
            raise ValueError("unexpected control content " + path)
        files[path] = s.replace(old,new,1).encode()
    def append(path, content):
        files[path] += ("\n" + content + "\n").encode()
    manifest = json.loads(files["plugin.json"])
    if manifest["name"] != "morphe" or manifest["version"] != "0.1.0-beta.3":
        raise ValueError("control manifest mismatch")
    manifest["version"] = VERSION
    files["plugin.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    replace(SKILL, "candidate v0.1.0-beta.3)", f"candidate v{VERSION}, F4.1 design-context revision)")
    replace(SKILL, "## 3. SYNTHESIS", """For substantial design (not a legacy category lookup or small scoped edit), use
[ATLAS-SECTION-RESEARCH.md](references/ATLAS-SECTION-RESEARCH.md) before synthesizing.
Start with the actual identity and inventory of user-facing regions, tasks, states and devices.
For each region, research sector peers plus task-specific patterns; rank eligible role leads separately
from the unchanged ATLAS-ROUTING queue. Source recommendations alone are not inspected sections.
If the sector changes, re-evaluate the research question, not merely the palette; identical generic
sources may remain eligible, but sector-specific coverage must be observed or explicitly pending.

## 3. SYNTHESIS""")
    replace(SKILL, "## 4. IMPLEMENT", """For a substantial new visual direction, read
[IDENTITY-PREFLIGHT.md](references/IDENTITY-PREFLIGHT.md) and
[F41-VISUAL-LAB.md](references/F41-VISUAL-LAB.md) **before coding**.
Compare actual type roles, media requirements and materially different reading paths within the
same brand/functional constraints; do not default to system-ui or assign a fixed font per sector.
A generic or existing approved family may be retained with demonstrated contextual rationale.
Record alternatives, exact section observations or gaps, selection and verification in a concise
private working trace. When tools or assets are unavailable, deliver the requested usable result
as an explicitly unvalidated hypothesis; never manufacture a visual receipt to close a gate.

## 4. IMPLEMENT""")
    replace(SKILL, "Question unsupported claims", """For substantial designs, also run the F4.1 visual-lab checks:
use the actual platform-rendered type for display/body/controls/data (not just CSS declarations),
inspect glyphs, hierarchy and region geometry at the relevant widths; compare with the selected
direction and previously rejected composition where authorized. Test existing controls and behavior
before and after. Missing observations, undeclared fallbacks, repeated unreasoned shells or changed
scope prevent claiming visual readiness. Human aesthetic approval remains separate.

Question unsupported claims""")
    files[REF+"ATLAS-SECTION-RESEARCH.md"] = section_guide(load_sources(ROOT/"atlas/sources.jsonl")).encode()
    for n in ("IDENTITY-PREFLIGHT.md", "F41-VISUAL-LAB.md"):
        files[REF+n] = (GUIDES/n).read_bytes()
    append("README.md", f"## F4.1 — {VERSION} (ChatGPT candidate only)\n\n"
           "Adds role-aware research, identity preflight and visual/typographic laboratory guidance. "
           "Legacy discovery and exact evidence remain unchanged. No CORE version or release change. "
           "Use the ZIP with root plugin.json and skills/morphe/SKILL.md, not audit archives. "
           "Actual account import and human visual acceptance are separate gates.")
    append("SOURCE-MAP.md", "## F4.1 provenance\n\nPrior beta.3 ZIP SHA-256: `"+CONTROL_SHA256+
           "`. Section guide is generated from section_context.py and canonical atlas/sources.jsonl. "
           "Identity and visual gates adapt the existing portable lab art_direction, creative_gate, "
           "typography_lab and visual_rhythm guidance into manual instructions. No executable or font "
           "assets, external service, new observed evidence or private information is shipped.")
    if set(files) != set(control) | NEW:
        raise ValueError("unexpected paths")
    if {k for k in control if control[k] != files[k]} != CHANGED:
        raise ValueError("unexpected changes to historical resources")
    return files

def build(base, output):
    if output.exists():
        raise FileExistsError(output)
    data = archive(candidate_files(Path(base).read_bytes()))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as f:
        f.write(data)
    return sha(data)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-zip",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    args=p.parse_args()
    print(build(args.base_zip,args.output))
if __name__=="__main__":
    main()
