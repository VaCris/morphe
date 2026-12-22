"""Build a skills-only ChatGPT plugin candidate from the existing beta package."""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'atlas'))
from source_router import CATEGORIES, TOPICS, category_leads, leads, load_sources

BASE_VERSION = '0.1.0-beta.1'
CANDIDATE_VERSION = '0.1.0-beta.2'
SKILL = Path('skills/morphe/SKILL.md')
REF = SKILL.parent / 'references'
BASE_FILES = {
    Path('LICENSE'): 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4',
    Path('NOTICE'): '9e86c7571a1b4cd8e3a42436f7125b7ee45cee3072e187c27f32af3183b4cb7f',
    Path('README.md'): 'c044784bbca807c283caf678f1269c47ee630c9cb674c5abc3e1049044e79ab2',
    Path('SOURCE-MAP.md'): '2d2c4b371c1f3879fa8f93d92d58f6bad97bb3f16eb7a9c91c80aa931c02219e',
    Path('assets/icon-dark.png'): '936db00d6a36671d853d4211eaf775a72fbd65223d9cf28fbeb10e7c4da0eb63',
    Path('assets/icon.png'): 'd1af85ba4d9b60a9a8b81cf1d5da44bf1212acfc8fcd073794fa26696619cc12',
    Path('plugin.json'): '214ecd8d89e4fc766be31f9708260c8eabc6670f198a72fb8e4e31d647973afe',
    Path('skills/morphe/SKILL.md'): 'dec091a4c7665a7fe96eca57539a5079d2f624b133e31f018d9ad2f586ae5191',
    Path('skills/morphe/references/ATLAS-CATALOG.md'): '1d8d2a21e614c272f7fe020d0633f1ea6e41254f50b157ad79e06c994669c377',
    Path('skills/morphe/references/ATLAS-METHOD.md'): '0b9d406675f43b59b9add4a2b120e4e5b0ee1eb9ed7d793c9766b9607c2954eb',
    Path('skills/morphe/references/COMPOSITION.md'): '9b07c2a7255085590a413bb7a48fd661a44d88e0c8c0719b0290c3c4948d38ec',
    Path('skills/morphe/references/DESIGN-CONTRACT.md'): '5b6e4cc9f0bc8a4966bbd8586ad3693419a56b4d884b5ccdc959e239b4fa362f',
    Path('skills/morphe/references/INTERACTION.md'): '398b49467925ea3f90a68e753f0b30d26b8f58b2ede250899e2a37e240cc3364',
    Path('skills/morphe/references/RUNTIME.md'): '06b15763e02d7185bfcb71023809f6303e2382898e0c848f844871ec15d26f58',
    Path('skills/morphe/references/VALIDATION.md'): '1cea6588c46e4f05d4a87a6160cf9d73b6c9e79477861057cf50ba303fd687dd',
    Path('skills/morphe/references/VISUAL-QA.md'): 'b81d8c2c847a200a51cefce67509d1df86aca2766fd91c98dc1dc430675a6790',
}
MANIFESTS = [Path('plugin.json'), Path('.codex-plugin/plugin.json')]
NEW_REF = REF / 'ATLAS-DISCOVERY.md'
DISCOVERY_RULE = (
    'For substantial direction, also consult [ATLAS-DISCOVERY.md](references/ATLAS-DISCOVERY.md). '
    'Classify sector, page type, primary task and needed section; choose the relevant primary category '
    'and explicit topic(s), then resolve ordered SRC IDs in the category tables. Consult a small relevant '
    'subset, not the entire registry by default. SRC records are discovery leads, never direct visual, '
    'interaction or exact-context evidence. Retain REF/VIS/PAT matching and explicitly state gaps. '
    'Inspect actual sources when authorized; report inaccessible sources and do not infer licenses or quality. '
    'The topic order is editorial, not a quality score. No Python or CORE CLI is required for this manual lookup.'
)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def index(records):
    if len(records) != 59 or any('primary_category' not in x for x in records):
        raise ValueError('expected the complete 59-source categorized registry')
    result = [
        '# ATLAS — discovery lookup (59 sources)',
        '',
        'Read this separately from ATLAS-CATALOG.md (historical REF/VIS/PAT evidence). '
        'These are research leads, not observed design examples or reuse rights. '
        'Choose by category and topic according to the task; inspect a small relevant subset. '
        'Topic lists are editorial priority order, not quality ranks. No live lookup or external calls are implied.',
        '',
        '## Topic routes (in priority order)',
        '',
        '| Topic | Ordered source IDs |',
        '| --- | --- |',
    ]
    for topic in TOPICS:
        result.append('| ' + topic + ' | ' + ', '.join(r['id'] for r in leads(records, topic)) + ' |')
    result += ['', '## Category lookup (stable ID order)', '']
    for category in CATEGORIES:
        result += ['### ' + category, '', '| ID | Source | Consult for | Source status and provenance |',
                   '| --- | --- | --- | --- |']
        for r in category_leads(records, category):
            # Source rows already come from the reviewed Markdown/JSONL catalog.
            fields = [r['id'], f"[{r['name']}]({r['url']})", r['consult_for'],
                      f"{r['discovery_status']} · `{r['registry_revision']}` / `{r['registry_path']}`"]
            result.append('| ' + ' | '.join(v.replace('|', r'\|').replace('\n', ' ') for v in fields) + ' |')
        result.append('')
    return '\n'.join(result) + '\n'

def replace_exact(path, old, new):
    original = path.read_text(encoding='utf-8')
    if original.count(old) != 1:
        raise ValueError(f'unexpected baseline content: {path.name}')
    path.write_text(original.replace(old, new, 1), encoding='utf-8')

def baseline_manifest_paths(found):
    public = set(BASE_FILES)
    generated = MANIFESTS[1]
    if found not in (public, public | {generated}):
        raise ValueError('unexpected beta package contents; do not overwrite or migrate unknown files')
    return [p for p in MANIFESTS if p in found]

def build(base, output):
    base, output = base.resolve(), output.resolve()
    if not base.is_dir() or output.exists() or output.is_relative_to(base):
        raise ValueError('provide the existing beta directory and a new external output directory')
    # Read the known beta only. Reject any unexpected/symlinked payload, preserving original bytes.
    found = set()
    for p in base.rglob('*'):
        if p.is_symlink():
            raise ValueError('symlinks are not permitted in the baseline package')
        if p.is_file():
            found.add(p.relative_to(base))
    manifest_paths = baseline_manifest_paths(found)
    for p, expected in BASE_FILES.items():
        if digest(base / p) != expected:
            raise ValueError(f'baseline changed: {p}')
    manifests = []
    for p in manifest_paths:
        data = json.loads((base / p).read_text(encoding='utf-8'))
        if data.get('name') != 'morphe' or data.get('version') != BASE_VERSION:
            raise ValueError('not the supported original beta')
        data['version'] = CANDIDATE_VERSION
        manifests.append((p, data))
    records = load_sources(ROOT / 'atlas/sources.jsonl')
    output.mkdir(parents=True, exist_ok=False)
    try:
        for p in sorted(found):
            (output / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(base / p, output / p)
        for p, data in manifests:
            (output / p).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        replace_exact(output / SKILL, 'ChatGPT adaptation of MORPHÉ v0.1.0-beta.1 (experimental).',
                      'ChatGPT adaptation of MORPHÉ (experimental browser candidate v0.1.0-beta.2).')
        replace_exact(output / SKILL, '## 3. SYNTHESIS', DISCOVERY_RULE + '\n\n## 3. SYNTHESIS')
        (output / NEW_REF).write_text(index(records), encoding='utf-8')
        with (output / REF / 'ATLAS-METHOD.md').open('a', encoding='utf-8') as f:
            f.write('\n## Discovery lookup\n\nConsult [ATLAS-DISCOVERY.md](ATLAS-DISCOVERY.md) by category and topic. '
                    'SRC leads do not replace exact REF/VIS/PAT evidence or close missing-context gaps.\n')
        with (output / REF / 'RUNTIME.md').open('a', encoding='utf-8') as f:
            f.write('\nCandidate beta.2 adds a static 59-source discovery index: seven categories, 35 topics. '
                    'The index is derived from the reviewed canonical JSONL at build time. No Python, executable '
                    'scripts, external service or local tool emulation is added to the plugin. '
                    'Account import and real model-behavior validation remain separate.\n')
        replace_exact(output / 'README.md', 'Version: 0.1.0-beta.1', 'Version: 0.1.0-beta.2 (candidate)')
        with (output / 'README.md').open('a', encoding='utf-8') as f:
            f.write('\n## Candidate delta / Cambios\n\n59 discovery leads; 7 primary categories; 35 topics. '
                    'The original evidence catalog, design guides, license, notices and branding remain unchanged. '
                    'No installed plugin is replaced by this build.\n')
        with (output / 'SOURCE-MAP.md').open('a', encoding='utf-8') as f:
            f.write('\n## Browser candidate delta\n\nATLAS-DISCOVERY.md: generated from atlas/sources.jsonl '
                    'using the canonical source_router.py topic/category ordering. Source-level revision and path '
                    'are retained inline. SKILL.md and ATLAS-METHOD.md add the manual lookup workflow; RUNTIME.md '
                    'clarifies capabilities. Manifest version advanced locally for candidate review only.\n')
    except Exception:
        shutil.rmtree(output)
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True, help='extracted original beta plugin directory (read-only)')
    parser.add_argument('--output', type=Path, required=True, help='new candidate directory; never overwrite')
    args = parser.parse_args()
    build(args.base, args.output)
    print(f'Candidate built: {args.output}')

if __name__ == '__main__':
    main()
