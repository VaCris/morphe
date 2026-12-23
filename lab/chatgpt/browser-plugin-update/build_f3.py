"""Build a deterministic, skills-only F3 candidate from the immutable beta.2 ZIP."""
import argparse
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'atlas'))
from source_router import (CATEGORIES, TOPICS, INTENT_TOPICS, SECTOR_PAGE_HINTS,
                           SECTOR_PAGES, PRODUCT_PAGES, RECOMMENDED_LIMIT, load_sources)
from query import load_records, load_visual_records
from patterns import load_patterns
from build_candidate import index as discovery_index

BASE_SHA256 = '5d38fbe7697bd3f1af32901b951aa52813c49c90e1f71f4cc8829089539b36fa'
BASE_VERSION = '0.1.0-beta.2'
CANDIDATE_VERSION = '0.1.0-beta.3'
SKILL = 'skills/morphe/SKILL.md'
REF = 'skills/morphe/references/'
ROUTING = REF + 'ATLAS-ROUTING.md'
TRANSFERS = REF + 'ATLAS-TRANSFERS.md'
BASE_PATHS = frozenset([
    'LICENSE', 'NOTICE', 'README.md', 'SOURCE-MAP.md', 'assets/icon.png',
    'assets/icon-dark.png', 'plugin.json', SKILL,
    *(REF + name + '.md' for name in ('ATLAS-CATALOG','ATLAS-DISCOVERY','ATLAS-METHOD',
        'COMPOSITION','DESIGN-CONTRACT','INTERACTION','RUNTIME','VALIDATION','VISUAL-QA')),
])
CHANGED = frozenset(('plugin.json', 'README.md', 'SOURCE-MAP.md', SKILL,
                     REF + 'ATLAS-METHOD.md', REF + 'RUNTIME.md', REF + 'ATLAS-DISCOVERY.md'))
NEW = frozenset((ROUTING, TRANSFERS))

def sha(data):
    return hashlib.sha256(data).hexdigest()

def table(headers, rows):
    def cell(x):
        return str(x).replace('|', r'\|').replace('\n', ' ')
    return '\n'.join(['| ' + ' | '.join(headers) + ' |',
                        '| ' + ' | '.join('---' for _ in headers) + ' |',
                        *('| ' + ' | '.join(cell(x) for x in row) + ' |' for row in rows)])

def routing_guide(records):
    # Numeric priorities are necessary: rank position alone cannot compare
    # topics with differently spaced editorial priority values.
    topics = [(t, ', '.join(f"{r['id']}:{r['topics'][t]}" for r in sorted(records,
                   key=lambda r: (r['topics'].get(t, 10**9), r['id'])) if t in r['topics']))
              for t in TOPICS]
    cats = [(c, ', '.join(sorted(r['id'] for r in records if r['primary_category'] == c))) for c in CATEGORIES]
    return '\n\n'.join([
        '# ATLAS — contextual research queue (F1 manual parity)',
        'Use with ATLAS-DISCOVERY.md for names, URLs, provenance and limits. This is a manual '
        'lookup, not an executed router or proof of relevance, availability or sector coverage.',
        'Record the actual sector, exact page type, primary task/intent, requested sections, explicit discovery topics '
        'and selected categories. Do not invent a category or a context. Deduplicate repeated input keys in first-request order. '
        'For discovery aliases only, casefold, strip accents, replace punctuation/hyphens with spaces and collapse whitespace; '
        'do not apply this normalization to exact REF/VIS/PAT matching. Match the entire normalized intent to an alias below, '
        'or to a normalized topic name; otherwise infer no intent topics. Use sector hints only for the exact normalized '
        'sector and exact page-type pair. Whole-page topic is sector for the listed sector pages, product-page for the '
        'listed product pages, otherwise none.',
        '## Priority procedure\n'
        'For each unique SRC ID retain every matching route and topic priority. Topic rank is the numeric editorial '
        'priority shown below, not a quality score. For each tier with multiple matches use the smallest pair '
        '(priority, topic position in its requested list, starting at zero). Sort IDs by these keys in order, '
        'ascending (false before true), with ID as the last tie-breaker:\n'
        '- Explicit topic: (0, best priority, topic position, category not selected, selected category position or zero).\n'
        '- Selected category without explicit topic: (1, first matching contextual tier index, best priority, '
        'topic position, category position). Contextual tiers in order: intent, section, sector hint, whole page '
        '(indices 0–3); category-only uses (5, 0, 0).\n'
        '- Other context: (2 for intent / 3 for section / 4 for sector hint / 5 for whole page, best priority, topic position).\n'
        'Retain each ID once, not each domain once; distinct registry paths remain distinct. Preserve the full matching '
        f'queue and all matching reasons, but recommend at most {RECOMMENDED_LIMIT} starting leads. If nothing matches, '
        'leave the queue empty; do not fabricate a fallback. Report discovery_lead and sector_coverage: unverified. '
        'Never use SRC as observed evidence or to close an exact evidence gap.',
        '## Page classifications\n' + table(('Route','Page types'), [
            ('sector', ', '.join(sorted(SECTOR_PAGES))), ('product-page', ', '.join(sorted(PRODUCT_PAGES)))]),
        '## Intent aliases\n' + table(('Alias','Topics'), [(k, ', '.join(v)) for k,v in sorted(INTENT_TOPICS.items())]),
        '## Sector/page hints\n' + table(('Sector','Page type','Topics'), [(s,p,', '.join(v)) for (s,p),v in sorted(SECTOR_PAGE_HINTS.items())]),
        '## Topic ranks\n' + table(('Topic','ID:priority'), topics),
        '## Category IDs\n' + table(('Category','IDs'), cats),
    ]) + '\n'

def transfer_guide(references, visuals, patterns):
    # Use the full independent intent list of each row. A VIS may match while
    # its linked parent REF does not (e.g. request-demo for REF-003).
    rows = []
    for r in references:
        rows.append((r['id'], r['sector'], r['page_type'], ', '.join(r['intents']),
                     'text_extract', 'text_context', '-', '-', '-', r['source_url']))
    for r in visuals:
        viewport = r['viewport']
        captured = viewport if r['evidence'] == 'screenshot' else '-'
        uses = 'visual_composition' + (', ' + captured + '_viewport' if captured != '-' else '')
        rows.append((r['id'], r['sector'], r['page_type'], ', '.join(r['intents']),
                     r['evidence'], uses, captured, '-', r['source_reference_id'], r['source_url']))
    for r in patterns:
        captured = ', '.join(v for v in ('wide','narrow') if v not in r['missing_viewports']) or '-'
        rows.append((r['id'], r['sector'], r['page_type'], ', '.join(r['intents']),
                     'candidate_pattern', 'pattern_candidate', captured, r['section'],
                     ', '.join(r['evidence_ids']), ', '.join(sorted({v['source_url'] for v in r['evidence']}))))
    return '\n\n'.join([
        '# SYNTHESIS — contextual transfers (F2 manual parity)',
        'Read ATLAS-CATALOG.md for observations, limitations and candidate mechanisms; this exact applicability '
        'index is derived from canonical validated REF/VIS/PAT records. Match sector AND page type AND intent '
        'exactly on each individual row. Do not inherit a REF intent from a VIS or the reverse. '
        'PAT must also match the requested section and all linked visual evidence. Never use a SRC, SEC, CMP, analogy, '
        'unreturned or fabricated ID as exact transfer evidence. New live observations remain separately labeled.',
        'For each requested section, decide every exact PAT (use true/false and a concrete contextual reason). '
        'Create one structured transfer row: section, approach, evidence (list of id + use_as), rationale and planned verification. '
        'Approaches: candidate_pattern (cite each selected local PAT), contextual_hypothesis (REF/VIS only), '
        'original_hypothesis or research_pending (no evidence citations). Reject duplicate citations, wrong sections, '
        'rejected patterns and unsupported uses. Every selected PAT must be cited in its own section. '
        'A REF can inform text context only; a VIS preview can inform visual composition only and has unknown viewport. '
        'Actual screenshots support their recorded viewport class, not actual responsiveness. A PAT is a candidate; '
        'its linked recorded viewport classes are not proof of a working layout. A missing pattern or viewport is an explicit gap.',
        'Use this checklist manually, before implementation. Output a concise trace in the handoff, not product UI. '
        'Distinguish planned checks from actually executed checks. Do not emit a CORE structural receipt, say quality_verified '
        'or completion_allowed, claim a native write gate or imply browser verification merely from reading this guide. '
        'If the checklist cannot be completed, declare the limitation. Small edits retain existing scope and need no extra ritual.',
        '## Exact applicability rows\n' + table(('ID','Sector','Page type','Intents','Kind','Uses','Recorded viewports','Section',
                                                 'Linked IDs','Source URLs'), sorted(rows)),
    ]) + '\n'

def read_base(data):
    if sha(data) != BASE_SHA256:
        raise ValueError('beta.2 ZIP checksum differs; use the immutable published asset')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != BASE_PATHS:
            raise ValueError('unexpected base ZIP paths')
        return {n: z.read(n) for n in sorted(names)}

def candidate_files(base_data):
    files = read_base(base_data)
    atlas = ROOT / 'atlas'
    sources = load_sources(atlas / 'sources.jsonl')
    refs = load_records(atlas / 'references.jsonl')
    visuals = load_visual_records(atlas / 'visual-observations.jsonl', refs)
    patterns = load_patterns(atlas / 'patterns.jsonl', visuals)
    def replace(path, old, new):
        data = files[path].decode('utf-8')
        if data.count(old) != 1:
            raise ValueError('unexpected base content: ' + path)
        files[path] = data.replace(old, new, 1).encode('utf-8')
    def append(path, content):
        files[path] += ('\n' + content + '\n').encode('utf-8')
    manifest = json.loads(files['plugin.json'])
    if manifest.get('name') != 'morphe' or manifest.get('version') != BASE_VERSION:
        raise ValueError('unexpected manifest identity')
    manifest['version'] = CANDIDATE_VERSION
    files['plugin.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
    replace(SKILL, 'candidate v0.1.0-beta.2', 'candidate v0.1.0-beta.3')
    replace(SKILL, '## 3. SYNTHESIS', 'For ranked, deduplicated contextual discovery consult '
            '[ATLAS-ROUTING.md](references/ATLAS-ROUTING.md). Apply its explicit-topic/category/context order '
            'and preserve every matching reason. Do not claim that the manual lookup executed CORE.\n\n## 3. SYNTHESIS')
    replace(SKILL, '## 4. IMPLEMENT', 'For substantial contextual synthesis consult '
            '[ATLAS-TRANSFERS.md](references/ATLAS-TRANSFERS.md). Check exact per-record intent and section, '
            'typed citations, rejected patterns and evidence gaps manually before implementing; keep verification '
            'planned until actually executed. No automatic receipt or approval.\n\n## 4. IMPLEMENT')
    files[REF + 'ATLAS-DISCOVERY.md'] = discovery_index(sources).encode('utf-8')
    files[ROUTING] = routing_guide(sources).encode('utf-8')
    files[TRANSFERS] = transfer_guide(refs, visuals, patterns).encode('utf-8')
    append(REF + 'ATLAS-METHOD.md', '## F3 contextual parity\n\nUse [ATLAS-ROUTING.md](ATLAS-ROUTING.md) '
           'for deduplicated discovery and [ATLAS-TRANSFERS.md](ATLAS-TRANSFERS.md) for exact, typed proposed transfers. '
           'The two tracks are separate. Report gaps; the static guides do not execute a validator.')
    append(REF + 'RUNTIME.md', '## F3 candidate\n\nManual contextual routing and transfer guidance only. '
           'No local CORE, Python, Kilo, background tasks, persistence or runtime gate is shipped. '
           'An independent installed-account prompt trial and human design assessment remain pending.')
    replace('README.md', 'Version: 0.1.0-beta.2 (candidate)', 'Version: 0.1.0-beta.3 (F3 development candidate)')
    append('README.md', '## F3 / Desarrollo\n\nAdds two static guides for contextual routing and transfer. '
           'No release, production installation or promotion is implied. Preserve the published beta.2 ZIP for rollback. '
           'No actual account import or independent model behavior test of F3 is claimed.')
    append('SOURCE-MAP.md', '## F3 candidate provenance\n\nImmutable base ZIP SHA-256: `' + BASE_SHA256 +
           '`. The routing guide is generated from atlas/sources.jsonl and atlas/source_router.py; the transfer guide '
           'from the validated exact REF/VIS/PAT catalog and F2 contract in core/synthesis.py. '
           'Prior catalog, design guides, notices and icons remain byte-identical. No executable or private data is shipped.')
    if set(files) != BASE_PATHS | NEW:
        raise ValueError('unexpected candidate paths')
    return files

def archive(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_STORED) as z:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo(path, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    return stream.getvalue()

def build(base, output):
    # Read immutable input, create only a new file, no extraction or overwrite.
    if output.exists() or output.is_symlink() or base.resolve() == output.resolve():
        raise ValueError('candidate output must be a new path')
    data = archive(candidate_files(base.read_bytes()))
    with output.open('xb') as f:
        f.write(data)
    return sha(data)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base-zip', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    try:
        print(build(args.base_zip, args.output))
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        p.error(str(exc))

if __name__ == '__main__':
    main()
