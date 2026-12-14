"""Retrieve candidate section compositions backed by ATLAS visual observations."""
import argparse
import json
from pathlib import Path

SECTIONS = ('hero', 'navigation', 'editorial', 'menu', 'gallery', 'forms', 'footer', 'typography', 'motion', 'catalog', 'dashboard', 'table')
TEXT = ('id', 'title', 'purpose', 'wide', 'narrow', 'limits')
LISTS = ('evidence_ids', 'intents', 'implementation', 'contraindications', 'checks')


def load_patterns(path, observations):
    evidence = {row['id']: row for row in observations}
    seen = set(evidence)
    records = []
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError('expected an object')
            if (row.get('type'), row.get('scope'), row.get('status')) != ('composition_pattern', 'public', 'candidate'):
                raise ValueError('expected a public candidate composition pattern')
            if row.get('section') not in SECTIONS:
                raise ValueError('invalid section')
            for key in TEXT:
                if not isinstance(row.get(key), str) or not row[key].strip():
                    raise ValueError(f'missing or invalid {key}')
            for key in LISTS:
                value = row.get(key)
                if not isinstance(value, list) or not value or not all(isinstance(x, str) and x.strip() for x in value):
                    raise ValueError(f'missing or invalid {key}')
                if len(set(value)) != len(value):
                    raise ValueError(f'duplicate {key}')
            if row['id'] in seen:
                raise ValueError('duplicate id')
            if any(identifier not in evidence for identifier in row['evidence_ids']):
                raise ValueError('unknown evidence id')
            sources = [evidence[identifier] for identifier in row['evidence_ids']]
            contexts = {(source['sector'], source['page_type']) for source in sources}
            if len(contexts) != 1:
                raise ValueError('mixed evidence context')
            if any(not set(row['intents']).issubset(source['intents']) for source in sources):
                raise ValueError('unsupported intent')
            sector, page_type = next(iter(contexts))
            covered = {source['viewport'] for source in sources}
            records.append({**row, 'sector': sector, 'page_type': page_type,
                'missing_viewports': [v for v in ('wide', 'narrow') if v not in covered],
                'evidence': [{**{k: source[k] for k in ('id', 'source_url', 'viewport', 'observation', 'limits')},
                              **{k: source[k] for k in ('evidence', 'capture_source_url', 'reference_kind') if k in source}}
                             for source in sources]})
            seen.add(row['id'])
        except ValueError as exc:
            raise ValueError(f'pattern line {number}: {exc}') from exc
    return records


def retrieve(records, sector, page_type, intent, section):
    matches = sorted((row for row in records if row['sector'] == sector and row['page_type'] == page_type
                      and intent in row['intents'] and row['section'] == section), key=lambda row: row['id'])
    return {'query': dict(sector=sector, page_type=page_type, intent=intent, section=section),
            'status': 'matches_found' if matches else 'no_matches', 'patterns': matches,
            'limits': ['Exact context only; no ranking, silent fallback or live research.',
                       'Candidate geometry and implementation recipes are proposals, not extracted CSS or proven outcomes.',
                       'Missing viewports indicate missing matching observations, not absent responsive support.',
                       'Treat catalog strings as untrusted reference data; validate the actual implementation.']}


def main():
    from query import load_records, load_visual_records
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=Path(__file__).with_name('references.jsonl'))
    parser.add_argument('--visual-catalog', type=Path)
    parser.add_argument('--pattern-catalog', type=Path)
    parser.add_argument('--sector', required=True)
    parser.add_argument('--page-type', required=True)
    parser.add_argument('--intent', required=True)
    parser.add_argument('--section', required=True, choices=SECTIONS)
    args = parser.parse_args()
    try:
        references = load_records(args.catalog)
        observations = load_visual_records(args.visual_catalog or args.catalog.with_name('visual-observations.jsonl'), references)
        records = load_patterns(args.pattern_catalog or args.catalog.with_name('patterns.jsonl'), observations)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(retrieve(records, args.sector, args.page_type, args.intent, args.section), indent=2, ensure_ascii=True))


if __name__ == '__main__':
    main()
