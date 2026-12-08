"""One maintainer-authorized materialization of an already tested CSS intervention."""
import argparse
import difflib
import json
import subprocess
import sys
from pathlib import Path

from lab import counterfactual as cf, lens, repair
from lab.functional import digest, read_regular, require

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = 'MORPHE-materialization-v1'


def fingerprints(data):
    return {name: digest(value) for name, value in data.items()}


def pinned_json(path, expected):
    raw = read_regular(path, limit=8 * 1024 * 1024)
    require(digest(raw) == expected, 'Pinned evidence hash mismatch: ' + path.name)
    return json.loads(raw)


def validated_intervention(reference, report_hash, data, integrity, summary, record,
                           variant_id, confirmed_clipping):
    """Recompute the comparison and exact variant bytes; no trust in a pass label alone."""
    require(summary['schema'] == cf.SCHEMA and summary['completion_allowed'] is False
            and summary['outcome'] == 'hypothesis_supported_in_measured_states'
            and summary['reference_report_sha256'] == report_hash
            and summary['reference_integrity'] == reference['integrity'] == integrity
            and summary['contract_sha256'] == reference['contract_sha256']
            and summary['original_unchanged'] is True
            and summary['baseline_reproduced'] is True and summary['baseline_mismatches'] == [],
            'Completed matching counterfactual evidence required')
    spec = cf.manifest(summary['manifest'])
    require(confirmed_clipping == (spec['goal'] == 'confirmed_clipping'),
            'Explicit clipping confirmation must match the measured goal')
    repair.require_repair_baseline(reference, confirmed_clipping)
    variants = [v for v in spec['variants'] if v['id'] == variant_id]
    require(len(variants) == 1, 'Select exactly one recorded intervention')
    intervention = variants[0]
    require(record['schema'] == 'MORPHE-counterfactual-observations-v2'
            and record['completion_allowed'] is False
            and record['intervention'] == intervention,
            'Variant record does not match selected intervention')
    patched = cf.bundle_variant(data, intervention)
    require(fingerprints(patched) == record['bundle_sha256'],
            'Exact tested bundle required')
    require(len(patched['style.css']) <= 2 * 1024 * 1024,
            'Materialized CSS exceeds LENS file limit')
    comparison = cf.compare_observations(reference, record['observations'], spec['goal'])
    require(comparison == summary['variants'][variant_id]
            and comparison['outcome'] == 'hypothesis_supported_in_measured_states',
            'Intervention is not supported by recomputed observations')
    return intervention, patched


def write_json(path, value):
    with path.open('x', encoding='utf-8') as handle:
        json.dump(value, handle, indent=2, ensure_ascii=True)
        handle.write('\n')


def command(evidence, name, argv, stdin=None, timeout=60):
    result = subprocess.run([sys.executable, *map(str, argv)], cwd=ROOT,
                            input=None if stdin is None else json.dumps(stdin),
                            text=True, capture_output=True, timeout=timeout)
    with (evidence / (name + '.stdout.json')).open('x', encoding='utf-8') as handle:
        handle.write(result.stdout)
    with (evidence / (name + '.stderr.txt')).open('x', encoding='utf-8') as handle:
        handle.write(result.stderr)
    require(result.returncode == 0, name + ' failed; inspect saved evidence')
    return json.loads(result.stdout)


def execute(args, result):
    reference, report_hash = repair.load_report(args.report)
    raw_contract = read_regular(args.contract, limit=65536)
    lens.filter_contract(json.loads(raw_contract))
    require(digest(raw_contract) == reference['contract_sha256'], 'Contract hash mismatch')
    summary = pinned_json(args.summary, args.summary_sha256)
    record = pinned_json(args.variant_record, args.variant_sha256)
    data, integrity = lens.snapshot(args.project, args.run)
    raw_state = read_regular(args.run / 'state.json')
    require(digest(raw_state) == integrity['state_sha256'], 'Original state changed')
    state = json.loads(raw_state)
    intervention, patched = validated_intervention(
        reference, report_hash, data, integrity, summary, record,
        args.variant_id, args.confirmed_clipping)
    result.update(reference_report_sha256=report_hash, reference_integrity=integrity,
                  summary_sha256=args.summary_sha256, variant_sha256=args.variant_sha256,
                  intervention=intervention, execution='maintainer_no_model',
                  launcher='not_applicable', external_review='pending')
    target, evidence = args.output / 'project', args.output / 'evidence'
    target.mkdir(mode=0o700)
    evidence.mkdir(mode=0o700)
    try:
        write_json(evidence / 'clone.json', repair.clone(
            args.project, args.run, args.report, args.contract, target, args.confirmed_clipping))
        core = [ROOT / 'core/workflow.py', '--run-dir', args.new_run]
        prepare = ['prepare', '--bind', '--compact', '--mode', 'implementation',
                   '--project', target, '--sector', args.sector, '--page-type', args.page_type,
                   '--intent', args.intent, '--brief',
                   'Maintainer reproduction of one measured CSS intervention; preserve existing product.',
                   '--entry', 'index.html', '--require', 'style.css', '--require', 'script.js']
        for section in args.section:
            prepare += ['--section', section]
        for name in state['required_links']:
            prepare += ['--require-linked', name]
        for name in state['required_text']:
            prepare += ['--require-text=' + name]
        for name in state['protect']:
            prepare += ['--protect', name]
        prepared = command(evidence, 'prepare', core + prepare)
        plan = dict(direction='Preserve existing art direction; no redesign.',
                    layout='Reproduce exactly the previously measured CSS intervention.',
                    media='Preserve protected assets and measured image dimensions.',
                    typography='No intended typography changes.',
                    components='Preserve existing controls and contents.',
                    responsive='Reproduce measured viewports; preserve legitimate internal scrolling.',
                    content='HTML and JavaScript remain byte-identical.',
                    pattern_decisions={k: {'use': False, 'reason': 'No new design pattern introduced.'}
                                       for k in prepared['candidate_ids']},
                    technical_commitments=[])
        write_json(evidence / 'plan-input.json', plan)
        command(evidence, 'plan', core + ['plan'], plan)
        auth = command(evidence, 'authorize-write', core + ['authorize-write', '--path', 'style.css'])
        require(auth['authorized'] is True and auth['path'] == 'style.css'
                and auth['bound'] is True and auth['run_dir'] == str(args.new_run),
                'Exact bound write authorization required')
        path = target / 'style.css'
        require(read_regular(path) == data['style.css'], 'Clone CSS changed before write')
        with path.open('ab') as handle:
            handle.write(cf.css(intervention))
        require(read_regular(path) == patched['style.css'], 'Persisted CSS differs')
        with (evidence / 'style.css.diff').open('x', encoding='utf-8') as handle:
            handle.writelines(difflib.unified_diff(
                data['style.css'].decode('utf-8').splitlines(True),
                patched['style.css'].decode('utf-8').splitlines(True),
                fromfile='baseline/style.css', tofile='candidate/style.css'))
        command(evidence, 'check', core + ['check'])
        review = dict(composition='Exact measured rule appended; fresh render pending.',
                      content='HTML and JavaScript preservation requires fingerprint validation.',
                      assets='No asset writes; fresh integrity check required.',
                      interaction='Prior measured intervention supports hypothesis; candidate render pending.',
                      blocking_findings=[], technical_claims=[])
        write_json(evidence / 'review-input.json', review)
        command(evidence, 'review', core + ['review'], review)
        completed = command(evidence, 'finish', core + ['finish'])
        require(completed['state'] == 'candidate_pending_external_review'
                and completed['completion_allowed'] is False, 'Unexpected CORE completion')
        current, candidate_integrity = lens.snapshot(target, args.new_run)
        require(fingerprints(current) == record['bundle_sha256'], 'Persisted bundle differs')
        lensdir = evidence / 'lens'
        lensdir.mkdir(mode=0o700)
        argv = ['-m', 'lab.lens', '--trusted-local', '--diagnosis', '--project', target,
                '--run', args.new_run, '--output', lensdir, '--contract', args.contract]
        if args.chromium:
            argv += ['--chromium', args.chromium]
        command(evidence, 'lens', argv, timeout=120)
        actual, _ = repair.load_report(lensdir / 'report.json')
        require(actual['integrity'] == candidate_integrity, 'Candidate changed during render')
        mismatches = cf.baseline_mismatches(record['observations'], actual)
        write_json(evidence / 'render-parity.json', dict(mismatches=mismatches,
                                                        completion_allowed=False))
        require(not mismatches, 'Persisted render differs from measured intervention')
        comparison = repair.verify(target, args.new_run, args.report, lensdir / 'report.json',
                                   ['style.css'], args.confirmed_clipping)
        write_json(evidence / 'comparison.json', comparison)
        require(comparison['outcome'] == 'candidate_pending_external_review',
                'Persisted repair comparison failed')
        result.update(outcome='candidate_pending_external_review', render_parity=True,
                      comparison=comparison, target=str(target), new_run=str(args.new_run))
    finally:
        result['original_unchanged'] = lens.snapshot(args.project, args.run)[1] == integrity
        require(result['original_unchanged'], 'Original changed during materialization')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('project', 'run', 'report', 'contract', 'summary', 'variant-record',
                 'output', 'new-run'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('summary-sha256', 'variant-sha256', 'variant-id', 'sector', 'page-type', 'intent'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--section', action='append', required=True)
    parser.add_argument('--trusted-local', action='store_true')
    parser.add_argument('--confirmed-clipping', action='store_true')
    parser.add_argument('--chromium')
    args = parser.parse_args()
    result = {'schema': SCHEMA, 'completion_allowed': False}
    ready = False
    try:
        require(args.trusted_local, 'Explicit authorization for reviewed synthetic local code required')
        for path in (args.output, args.new_run):
            lens.directory(path, private=True)
            for other in (args.project, args.run, ROOT):
                lens.separate(path, other)
            require(not any(path.iterdir()), 'Fresh empty output and RUN required')
        lens.separate(args.output, args.new_run)
        ready = True
        execute(args, result)
    except Exception as exc:
        result.update(outcome='blocked', error=str(exc))
    if ready:
        try:
            write_json(args.output / 'summary.json', result)
        except OSError as exc:
            result.update(outcome='blocked', error=str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0 if result.get('outcome') == 'candidate_pending_external_review' else 2


if __name__ == '__main__':
    raise SystemExit(main())
