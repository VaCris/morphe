"""Compare measured geometric progress; never authorize a partial repair."""
import argparse
import json
import math
import re
from pathlib import Path

from lab import counterfactual as cf
from lab.functional import FILES, digest, read_regular, require

SCHEMA = 'MORPHE-progress-v1'
RECORD_SCHEMA = 'MORPHE-partial-progress-observations-v1'
GEOMETRIC = ('.viewport', '.overflow')


def severity(m):
    g, width = m['geometry'], m['viewport'][0]
    values = (width, g['layout'], g['document'], g['visual'], g['scale'])
    require(all(type(x) in (int, float) and math.isfinite(x) and x > 0 for x in values),
            'Invalid geometry measurements')
    return (abs(g['layout'] - width), max(0, g['document'] - width),
            abs(g['visual'] - width), abs(g['scale'] - 1))


def validate_observations(report):
    require(report['outcome'] in ('pass', 'fail') and bool(report['checks'])
            and bool(report['measurements']), 'Completed observations required')
    require(all(c['status'] in ('pass', 'fail') for c in report['checks']),
            'Blocked checks cannot establish progress')
    failures = [c['id'] for c in report['checks'] if c['status'] == 'fail']
    require(report['outcome'] == ('fail' if failures else 'pass'),
            'Outcome and checks disagree')
    require(isinstance(report['denied_requests'], list), 'Missing request evidence')
    for m in report['measurements']:
        severity(m)
        g = m['geometry']
        cf.images(g)
        require(all(type(g[k]) is int and g[k] >= 0
                    for k in ('clipping_count', 'broken_images', 'nodes', 'scanned')),
                'Invalid geometry counts')
    return failures


def compare(before, after):
    """Strict monotone improvement of measured failed geometry checks only."""
    failures = validate_observations(before)
    remaining = validate_observations(after)
    require(all(k.endswith(GEOMETRIC) for k in failures),
            'Unsupported baseline failed checks')
    require(not before['denied_requests'] and all(
        m['geometry']['clipping_count'] == m['geometry']['broken_images'] == 0
        for m in before['measurements']), 'Baseline requires separate clipping, image or request review')
    full = cf.compare_observations(before, after, 'failed_checks')
    old, new = ({c['id']: c for c in r['checks']} for r in (before, after))
    functional_same = all(old[k] == new[k] for k in old if not k.endswith(GEOMETRIC))
    severity_regressions = []
    for x, y in zip(before['measurements'], after['measurements']):
        u, v = severity(x), severity(y)
        if any(b > a + 1e-9 for a, b in zip(u, v)):
            severity_regressions.append({'viewport': x['viewport'], 'state': x['state'],
                                         'before': list(u), 'after': list(v)})
    new_broken_images = any(m['geometry']['broken_images'] > 0 for m in after['measurements'])
    new_denied_requests = bool(after['denied_requests'])
    if (full['regressions'] or full['clipping_increased'] or not full['image_inventory_unchanged']
            or not functional_same or severity_regressions or new_broken_images or new_denied_requests):
        outcome = 'rejected_regression'
    elif not full['repaired_checks']:
        outcome = 'no_progress'
    elif remaining:
        outcome = 'partial_progress'
    else:
        require(full['outcome'] == 'hypothesis_supported_in_measured_states',
                'Strict comparator did not support completed transition')
        outcome = 'complete_in_measured_states'
    return {'schema': SCHEMA, 'completion_allowed': False, 'outcome': outcome,
            'before_failed': len(failures), 'after_failed': len(remaining),
            'repaired_checks': full['repaired_checks'], 'remaining_checks': full['remaining_checks'],
            'regressions': full['regressions'], 'clipping_increased': full['clipping_increased'],
            'image_inventory_unchanged': full['image_inventory_unchanged'],
            'functional_observations_unchanged': functional_same,
            'severity_regressions': severity_regressions, 'new_broken_images': new_broken_images,
            'new_denied_requests': new_denied_requests,
            'strict_counterfactual_outcome': full['outcome'],
            'materialization': 'not_authorized',
            'limits': ['Recorded experimental observations only; not live source or RUN authentication.',
                       'No proof of full content, intended scroll, visual quality or accessibility preservation.',
                       'Partial progress never satisfies the strict full-repair comparator.']}


def load_record(path, expected):
    raw = read_regular(path, limit=8 * 1024 * 1024)
    require(digest(raw) == expected, 'Pinned observation hash mismatch')
    record = json.loads(raw)
    require(record['schema'] == RECORD_SCHEMA and record['completion_allowed'] is False,
            'Experimental progress observation required')
    hashes = record['bundle_sha256']
    require(isinstance(hashes, dict) and set(hashes) == set(FILES)
            and all(isinstance(h, str) and re.fullmatch(r'[0-9a-f]{64}', h)
                    for h in hashes.values()), 'Exact three-file fingerprints required')
    return record


def compare_records(before, after):
    a, b = before['bundle_sha256'], after['bundle_sha256']
    require(all(a[k] == b[k] for k in FILES if k != 'style.css'),
            'Non-CSS bundle fingerprints changed')
    result = compare(before['observations'], after['observations'])
    require(result['outcome'] not in ('partial_progress', 'complete_in_measured_states')
            or a['style.css'] != b['style.css'], 'Measured improvement without CSS change')
    result.update(before_bundle_sha256=a, after_bundle_sha256=b)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after'):
        parser.add_argument('--' + name, type=Path, required=True)
        parser.add_argument('--' + name + '-sha256', required=True)
    args = parser.parse_args()
    try:
        before = load_record(args.before, args.before_sha256)
        after = load_record(args.after, args.after_sha256)
        result = compare_records(before, after)
        result.update(before_sha256=args.before_sha256, after_sha256=args.after_sha256)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
        result = {'schema': SCHEMA, 'completion_allowed': False,
                  'materialization': 'not_authorized', 'outcome': 'blocked', 'error': str(exc)}
    print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
    return {'partial_progress': 0, 'complete_in_measured_states': 0, 'no_progress': 1,
            'rejected_regression': 1, 'blocked': 2}[result['outcome']]


if __name__ == '__main__':
    raise SystemExit(main())
