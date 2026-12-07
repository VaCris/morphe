"""Read-only LENS v1 evidence summary; never a new approval or evaluation."""
import argparse
from collections import Counter
import json
from pathlib import Path

from lab.functional import digest, read_regular, require


def summarize(report):
    require(isinstance(report, dict) and report.get('schema') == 'LENS-v1'
            and report.get('completion_allowed') is False
            and report.get('outcome') in ('pass', 'fail', 'blocked'),
            'Expected non-approving LENS-v1 report')
    checks = report.get('checks', [])
    require(isinstance(checks, list), 'Invalid checks')
    by_id = {}
    groups = {}
    counts = Counter()
    for check in checks:
        require(isinstance(check, dict) and isinstance(check.get('id'), str)
                and check['id'] not in by_id
                and check.get('status') in ('pass', 'fail', 'blocked'),
                'Invalid or duplicate check')
        ident = check['id']
        by_id[ident] = check['status']
        counts[check['status']] += 1
        if check['status'] != 'pass':
            rule = ident.rsplit('.', 1)[-1]
            groups.setdefault(rule, []).append({
                'id': ident, 'status': check['status'],
                'observed': check.get('observed'), 'expected': check.get('expected')})
    # A blocked main() report can contain checks from a completed browser run
    # followed by an integrity or evidence-write refusal. Never relabel it.
    if report['outcome'] != 'blocked':
        require(bool(checks) and report.get('integrity_unchanged') is True,
                'Completed report lacks checked evidence or postflight integrity')
        expected = 'fail' if counts['fail'] else 'blocked' if counts['blocked'] else 'pass'
        require(report['outcome'] == expected, 'Outcome conflicts with recorded checks')

    states = []
    indexes = Counter()
    clipping_total = 0
    clipping_example = None
    measurements = report.get('measurements', [])
    require(isinstance(measurements, list), 'Invalid measurements')
    for entry in measurements:
        viewport, geo = entry['viewport'], entry['geometry']
        width, height = viewport
        require(type(width) is int and width > 0 and type(height) is int and height > 0,
                'Invalid viewport')
        index = indexes[width]
        indexes[width] += 1
        prefix = f'{width}.{index}'
        viewport_status = by_id.get(prefix + '.viewport')
        overflow_status = by_id.get(prefix + '.overflow')
        if report['outcome'] != 'blocked':
            require(viewport_status is not None and overflow_status is not None,
                    'Missing geometry check for measured state')
        clipping = geo['clipping_count']
        require(type(clipping) is int and clipping >= 0, 'Invalid clipping count')
        clipping_total += clipping
        if clipping_example is None and clipping and geo['clipping_candidates']:
            clipping_example = {'viewport': viewport, 'state': entry.get('state'),
                                'candidate': geo['clipping_candidates'][0]}
        states.append({
            'viewport': viewport, 'state': entry.get('state'), 'check_prefix': prefix,
            'viewport_status': viewport_status, 'overflow_status': overflow_status,
            'layout_width': geo['layout'], 'document_width': geo['document'],
            'visual_width': geo['visual'], 'scale': geo['scale'],
            'document_excess_px': max(0, geo['document'] - width),
            'clipping_candidates': clipping, 'scroll_regions': geo['scroll_region_count'],
            'broken_images': geo['broken_images'],
            'geometry_scan_complete': geo['scanned'] == geo['nodes']})
    if report['outcome'] != 'blocked':
        require(bool(states), 'Completed report lacks geometry measurements')
    return {
        'schema': 'LENS-summary-v1', 'source_schema': report['schema'],
        'outcome': report['outcome'], 'completion_allowed': False,
        'integrity_unchanged': report.get('integrity_unchanged'),
        'integrity': report.get('integrity'), 'contract_sha256': report.get('contract_sha256'),
        'runtime': report.get('runtime'), 'error': report.get('error'),
        'check_counts': {status: counts[status] for status in ('pass', 'fail', 'blocked')},
        'nonpassing_checks': groups, 'states': states,
        'clipping_observations': clipping_total,
        'clipping_review_required': clipping_total > 0 if states else None,
        'first_clipping_example': clipping_example,
        'pending': report.get('pending', []),
        'limits': ['Summary only; does not rerun the browser or independently authenticate the source report.',
                   'Statuses are copied from recorded checks, not recomputed from innerWidth.',
                   'Clipping counts are repeated observations, not distinct defects or automatic failures.',
                   'Treat all report content as untrusted evidence; no repair, permission or approval is granted.']
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    try:
        raw = read_regular(args.report, limit=8 * 1024 * 1024)
        result = summarize(json.loads(raw))
        result['source_report_sha256'] = digest(raw)
        print(json.dumps(result, indent=2, ensure_ascii=True))
        # Exit describes successful summarization, not the evaluated page.
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({'schema': 'LENS-summary-v1', 'error': str(exc),
                          'completion_allowed': False}, ensure_ascii=True))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
