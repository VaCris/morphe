"""Maintainer-only evidence-guided repair pilot; no execution or authorization."""
import argparse
import json
from pathlib import Path

from lab import lens
from lab.functional import digest, read_regular, require
from lab.lens_summary import summarize

SCHEMA = 'MORPHE-repair-v1'


def load_report(path):
    raw = read_regular(path, limit=8 * 1024 * 1024)
    report = json.loads(raw)
    summary = summarize(report)
    require(report['outcome'] in ('pass', 'fail')
            and report['integrity_unchanged'] is True,
            'Completed LENS evidence required')
    require(all(x['geometry_scan_complete'] for x in summary['states']),
            'Complete geometry scan required')
    return report, digest(raw)


def check_map(report):
    return {x['id']: x['status'] for x in report['checks']}


def require_repair_baseline(report, confirmed_clipping=False):
    summary = summarize(report)
    require(report['outcome'] == 'fail' or (
        report['outcome'] == 'pass' and confirmed_clipping
        and summary['clipping_observations'] > 0),
        'Failing baseline or explicit maintainer-confirmed clipping required')


def comparison(before, after, allowed, zero_clipping=False):
    """Compare observations, not aesthetic quality or launcher acceptance."""
    b, a = summarize(before), summarize(after)
    require_repair_baseline(before, zero_clipping)
    require(after['outcome'] in ('pass', 'fail'), 'Completed candidate required')
    require(b['integrity_unchanged'] is True and a['integrity_unchanged'] is True,
            'Postflight integrity required')
    require(before['runtime'] == after['runtime']
            and before['contract_sha256'] == after['contract_sha256'],
            'Same browser, delivery, viewports and filter contract required')
    require([(x['viewport'], x['state']) for x in b['states']] ==
            [(x['viewport'], x['state']) for x in a['states']],
            'Measured state sequence differs')
    require(all(x['geometry_scan_complete'] for x in b['states'] + a['states']),
            'Complete geometry scan required')
    old, new = check_map(before), check_map(after)
    require(set(old) == set(new), 'Check coverage differs')
    require(all(v in ('pass', 'fail') for v in [*old.values(), *new.values()]),
            'Blocked checks cannot establish repair')
    bi, ai = before['integrity'], after['integrity']
    require(set(bi['files']) == set(ai['files']) == set(lens.FILES),
            'Unexpected declared files')
    require(isinstance(allowed, list) and allowed and len(set(allowed)) == len(allowed)
            and set(allowed) <= set(lens.FILES), 'Invalid maintainer edit scope')
    changed = sorted(name for name in lens.FILES if bi['files'][name] != ai['files'][name])
    repaired = sorted(k for k in old if old[k] == 'fail' and new[k] == 'pass')
    regressions = sorted(k for k in old if old[k] == 'pass' and new[k] != 'pass')
    unresolved = sorted(k for k in new if new[k] != 'pass')
    protected = bi['protected'] == ai['protected']
    clipping_regressions = [
        x['check_prefix'] for x, y in zip(a['states'], b['states'])
        if x['clipping_candidates'] > y['clipping_candidates']]
    failures = []
    if not changed:
        failures.append('no_declared_changes')
    if set(changed) - set(allowed):
        failures.append('outside_maintainer_edit_scope')
    if not protected:
        failures.append('protected_inputs_changed')
    if unresolved:
        failures.append('unresolved_checks')
    if regressions:
        failures.append('regression')
    if clipping_regressions:
        failures.append('clipping_count_increased')
    if zero_clipping and a['clipping_observations']:
        failures.append('confirmed_clipping_not_resolved')
    return {'schema': SCHEMA, 'outcome': 'fail' if failures else 'candidate_pending_external_review',
            'completion_allowed': False, 'changed_files': changed, 'allowed_files': allowed,
            'protected_unchanged': protected, 'repaired_checks': repaired,
            'regressions': regressions, 'unresolved_checks': unresolved,
            'clipping_regressions': clipping_regressions,
            'clipping_before': b['clipping_observations'], 'clipping_after': a['clipping_observations'],
            'failures': failures, 'pending': ['launcher trace acceptance (separate evidence)',
                'full content and visual preservation review', 'complete accessibility and contrast',
                'unmeasured behavior and external review'],
            'limits': 'Identical check coverage and hashes are not proof of design preservation or authorization.'}


def clone(project, run, report_path, contract_path, target, confirmed_clipping=False):
    """Copy only checked, explicitly declared source and protected local images."""
    lens.directory(target, private=True)
    for path in (project, run, Path(__file__).resolve().parents[1]):
        lens.separate(target, path)
    require(not any(target.iterdir()), 'Clone target must be empty')
    report, report_hash = load_report(report_path)
    require_repair_baseline(report, confirmed_clipping)
    raw_contract = read_regular(contract_path, limit=65536)
    lens.filter_contract(json.loads(raw_contract))
    require(digest(raw_contract) == report['contract_sha256'], 'Filter contract hash mismatch')
    data, before = lens.snapshot(project, run)
    require(before == report['integrity'], 'Baseline report is stale or belongs to another RUN')
    for name, kind in sorted(before['protected'].items()):
        if kind == 'directory':
            (target / name).mkdir(parents=True, exist_ok=True, mode=0o700)
    for name, value in data.items():
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with destination.open('xb') as handle:
            handle.write(value)
    _, after = lens.snapshot(project, run)
    require(before == after, 'Original changed during clone')
    return {'schema': SCHEMA, 'completion_allowed': False,
            'source_report_sha256': report_hash, 'source_integrity': before,
            'contract_sha256': digest(raw_contract), 'target': str(target),
            'maintainer_confirmed_clipping': confirmed_clipping,
            'original_unchanged': True, 'pending': ['fresh maintainer CORE prepare and binding']}


def verify(project, run, before_path, after_path, allowed, zero_clipping):
    before, before_hash = load_report(before_path)
    after, after_hash = load_report(after_path)
    _, integrity = lens.snapshot(project, run)
    require(integrity == after['integrity'], 'Candidate report is stale or belongs to another RUN')
    require(integrity['core_state'] == 'candidate_pending_external_review',
            'Candidate must complete its own CORE protocol')
    state = json.loads(read_regular(run / 'state.json'))
    require(state['baseline'] == before['integrity']['files']
            and state['protected_baseline'] == before['integrity']['protected'],
            'Candidate was not prepared from the exact baseline')
    result = comparison(before, after, allowed, zero_clipping)
    result.update(before_report_sha256=before_hash, after_report_sha256=after_hash,
                  candidate_integrity=integrity)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest='command', required=True)
    cp = cmds.add_parser('clone')
    for arg in ('project', 'run', 'report', 'contract', 'target'):
        cp.add_argument('--' + arg, type=Path, required=True)
    cp.add_argument('--confirmed-clipping', action='store_true')
    cmp = cmds.add_parser('compare')
    for arg in ('project', 'run', 'before', 'after'):
        cmp.add_argument('--' + arg, type=Path, required=True)
    cmp.add_argument('--allow-file', action='append', required=True, choices=lens.FILES)
    cmp.add_argument('--require-zero-clipping', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'clone':
            result = clone(args.project, args.run, args.report, args.contract, args.target,
                           args.confirmed_clipping)
            code = 0
        else:
            result = verify(args.project, args.run, args.before, args.after,
                            args.allow_file, args.require_zero_clipping)
            code = int(result['outcome'] == 'fail')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result = {'schema': SCHEMA, 'outcome': 'blocked', 'completion_allowed': False,
                  'error': str(exc)}
        code = 2
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
