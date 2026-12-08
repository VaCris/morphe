"""Read-only one-round repair orchestration; never materializes or approves a candidate."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from lab import counterfactual as cf, hypotheses, lens, materialize, repair
from lab.functional import digest, read_regular, require

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = 'MORPHE-orchestration-v1'


def triage(report, confirmed_clipping=False):
    """Distinguish a measured healthy baseline from an execution refusal."""
    clips = sum(m['geometry']['clipping_count'] for m in report['measurements'])
    require(not confirmed_clipping or clips > 0, 'Clipping confirmation requires observations')
    if clips and not confirmed_clipping:
        return 'clipping_review_required'
    if report['outcome'] == 'pass' and not clips:
        return 'no_repair_needed_in_measured_states'
    return 'evaluate'


def decision(supported):
    if not supported:
        return 'no_supported_intervention'
    if len(supported) == 1:
        return 'intervention_supported'
    return 'multiple_supported_interventions'


def verified_options(reference, report_hash, data, integrity, summary, directory, manifest,
                     manifest_hash, confirmed_clipping):
    require(summary['schema'] == cf.SCHEMA and summary['completion_allowed'] is False
            and summary['reference_report_sha256'] == report_hash
            and summary['reference_integrity'] == integrity == reference['integrity']
            and summary['contract_sha256'] == reference['contract_sha256']
            and summary['manifest'] == manifest and summary['manifest_sha256'] == manifest_hash
            and summary['baseline_reproduced'] is True and summary['baseline_mismatches'] == []
            and summary['original_unchanged'] is True, 'Counterfactual evidence mismatch')
    ids = {v['id'] for v in manifest['variants']}
    require(set(summary['variants']) == ids, 'Incomplete variant results')
    baseline = json.loads(read_regular(directory / 'baseline' / 'observations.json',
                                      limit=8 * 1024 * 1024))
    require(baseline['schema'] == 'MORPHE-counterfactual-observations-v2'
            and baseline['completion_allowed'] is False and baseline['intervention'] is None
            and baseline['bundle_sha256'] == materialize.fingerprints(data)
            and not cf.baseline_mismatches(reference, baseline['observations']),
            'Counterfactual baseline record mismatch')
    supported = []
    for v in manifest['variants']:
        path = directory / v['id'] / 'observations.json'
        raw = read_regular(path, limit=8 * 1024 * 1024)
        record = json.loads(raw)
        require(record['schema'] == 'MORPHE-counterfactual-observations-v2'
                and record['completion_allowed'] is False and record['intervention'] == v
                and record['bundle_sha256'] == materialize.fingerprints(cf.bundle_variant(data, v)),
                'Counterfactual variant record mismatch')
        observed = cf.compare_observations(reference, record['observations'], manifest['goal'])
        require(observed == summary['variants'][v['id']], 'Variant comparison mismatch')
        if observed['outcome'] == 'hypothesis_supported_in_measured_states':
            materialize.validated_intervention(reference, report_hash, data, integrity,
                                                  summary, record, v['id'], confirmed_clipping)
            supported.append({'intervention': v, 'variant_record': str(path),
                              'variant_sha256': digest(raw)})
    expected = ('hypothesis_supported_in_measured_states' if supported else 'not_supported')
    require(summary['outcome'] == expected, 'Counterfactual outcome mismatch')
    return supported


def execute(args, result):
    report, report_hash = repair.load_report(args.report)
    require(report_hash == args.report_sha256, 'Pinned LENS report hash mismatch')
    raw_contract = read_regular(args.contract, limit=65536)
    lens.filter_contract(json.loads(raw_contract))
    require(digest(raw_contract) == report['contract_sha256'], 'Contract hash mismatch')
    data, integrity = lens.snapshot(args.project, args.run)
    require(integrity == report['integrity'], 'Reference is stale or belongs to another RUN')
    result.update(reference_report_sha256=report_hash, reference_integrity=integrity,
                  contract_sha256=digest(raw_contract), rounds=0, supported=[],
                  materialization='not_attempted', write_authorized=False,
                  external_review='pending')
    try:
        status = triage(report, args.confirmed_clipping)
        if status != 'evaluate':
            result['outcome'] = status
            return
        proposal = hypotheses.propose(report, args.confirmed_clipping)
        proposal['source_report_sha256'] = report_hash
        materialize.write_json(args.output / 'proposal.json', proposal)
        if proposal['outcome'] == 'no_hypothesis':
            result.update(outcome='abstained', reason=proposal['reason'])
            return
        require(proposal['outcome'] == 'proposed', 'Unexpected proposal outcome')
        manifest = cf.manifest(proposal['manifest'])
        # The only experiment round evaluates each hypothesis against the same baseline.
        path = args.output / 'manifest.json'
        materialize.write_json(path, manifest)
        manifest_hash = digest(read_regular(path))
        directory = args.output / 'counterfactual'
        directory.mkdir(mode=0o700)
        argv = [sys.executable, '-m', 'lab.counterfactual', '--trusted-local',
                '--project', str(args.project), '--run', str(args.run),
                '--report', str(args.report), '--contract', str(args.contract),
                '--manifest', str(path), '--output', str(directory)]
        if args.chromium:
            argv += ['--chromium', args.chromium]
        result['rounds'] = 1
        result['variant_count'] = len(manifest['variants'])
        with (args.output / 'counterfactual.stdout.json').open('xb') as stdout, \
             (args.output / 'counterfactual.stderr.txt').open('xb') as stderr:
            completed = subprocess.run(argv, cwd=ROOT, stdout=stdout, stderr=stderr,
                                       timeout=args.budget_seconds)
        result['counterfactual_exit'] = completed.returncode
        require(completed.returncode in (0, 1), 'Counterfactual execution blocked')
        summary_path = directory / 'summary.json'
        raw = read_regular(summary_path, limit=8 * 1024 * 1024)
        require(raw == read_regular(args.output / 'counterfactual.stdout.json',
                                    limit=8 * 1024 * 1024), 'Counterfactual summary mismatch')
        summary = json.loads(raw)
        supported = verified_options(report, report_hash, data, integrity, summary, directory,
                                     manifest, manifest_hash, args.confirmed_clipping)
        require(completed.returncode == (0 if supported else 1), 'Counterfactual exit mismatch')
        result.update(outcome=decision(supported), supported=supported,
                      summary=str(summary_path), summary_sha256=digest(raw))
    finally:
        result['original_unchanged'] = lens.snapshot(args.project, args.run)[1] == integrity
        require(result['original_unchanged'], 'Original changed during orchestration')
        require(digest(read_regular(args.report, limit=8 * 1024 * 1024)) == report_hash
                and read_regular(args.contract, limit=65536) == raw_contract,
                'Original evidence changed during orchestration')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('project', 'run', 'report', 'contract', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--report-sha256', required=True)
    parser.add_argument('--trusted-local', action='store_true')
    parser.add_argument('--confirmed-clipping', action='store_true')
    parser.add_argument('--chromium')
    parser.add_argument('--budget-seconds', type=int, default=180)
    args = parser.parse_args()
    result = {'schema': SCHEMA, 'completion_allowed': False,
              'limits': ['One bounded round, at most four independent CSS interventions.',
                         'No partial progress chaining, automatic selection among alternatives or materialization.',
                         'Measured outcomes do not prove design quality or production readiness.']}
    ready = False
    try:
        require(args.trusted_local, 'Explicit authorization for reviewed synthetic local code required')
        require(1 <= args.budget_seconds <= 600, 'Budget must be 1 to 600 seconds')
        lens.directory(args.output, private=True)
        for other in (args.project, args.run, ROOT):
            lens.separate(args.output, other)
        require(not any(args.output.iterdir()), 'Fresh empty output required')
        ready = True
        execute(args, result)
    except Exception as exc:
        result.update(outcome='blocked', error=str(exc), supported=[])
    if ready:
        try:
            materialize.write_json(args.output / 'summary.json', result)
        except OSError as exc:
            result.update(outcome='blocked', error=str(exc), supported=[])
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return {'intervention_supported': 0, 'multiple_supported_interventions': 0,
            'no_repair_needed_in_measured_states': 0, 'clipping_review_required': 1,
            'abstained': 1, 'no_supported_intervention': 1, 'blocked': 2}[result['outcome']]


if __name__ == '__main__':
    raise SystemExit(main())
