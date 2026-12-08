"""Maintainer-only bounded counterfactual CSS evaluation; no persisted source edits."""
import argparse
import json
import re
from pathlib import Path

from lab import lens, repair
from lab.functional import digest, read_regular, require

SCHEMA = 'MORPHE-counterfactual-v2'
VALUES = {'margin-inline': {'0'}, 'overflow': {'visible'},
          'min-width': {'0'}, 'max-width': {'100%'}, 'width': {'auto'}}


def manifest(raw):
    require(isinstance(raw, dict) and set(raw) == {'goal', 'variants'}
            and raw['goal'] in ('confirmed_clipping', 'failed_checks'),
            'Explicit supported goal and variants required')
    variants = raw['variants']
    require(isinstance(variants, list) and 1 <= len(variants) <= 4,
            'One to four interventions required')
    names, interventions = set(), set()
    for v in variants:
        require(isinstance(v, dict) and set(v) == {'id', 'selector', 'property', 'value'}
                and all(isinstance(x, str) for x in v.values()), 'Invalid intervention fields')
        require(re.fullmatch(r'[a-z][a-z0-9-]{0,47}', v['id'])
                and v['id'] != 'baseline' and v['id'] not in names,
                'Invalid or duplicate intervention ID')
        require(re.fullmatch(r'[.#]?[a-zA-Z][a-zA-Z0-9_-]{0,79}', v['selector']),
                'Only a single simple tag, class or ID selector is supported')
        require(v['property'] in VALUES and v['value'] in VALUES[v['property']],
                'Unsupported CSS intervention')
        identity = (v['selector'], v['property'], v['value'])
        require(identity not in interventions, 'Duplicate intervention')
        names.add(v['id'])
        interventions.add(identity)
    return raw


def css(v):
    return ('\n' + v['selector'] + ' { ' + v['property'] + ': ' + v['value'] + '; }\n').encode('ascii')


def bundle_variant(data, v):
    return {**data, 'style.css': data['style.css'] + css(v)}


def images(g):
    require(g['nodes'] == g['scanned'] and g['image_count'] == len(g['images']),
            'Complete DOM and image inventory required')
    return [{k: i[k] for k in ('src', 'alt', 'natural_width', 'natural_height',
                              'width', 'height', 'object_fit', 'complete')}
            for i in g['images']]


def runtime_equal(left, right):
    """Compare JSON representation exactly, including viewport order and dimensions."""
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(
        right, sort_keys=True, allow_nan=False)


def baseline_mismatches(reference, observations):
    """Ignore only runtime tuple/list representation, never measurement changes."""
    mismatches = []
    if not runtime_equal(reference['runtime'], observations['runtime']):
        mismatches.append('runtime')
    if reference['checks'] != observations['checks']:
        mismatches.append('checks')
    if [(m['viewport'], m['state'], m['geometry']) for m in reference['measurements']] != [
            (m['viewport'], m['state'], m['geometry']) for m in observations['measurements']]:
        mismatches.append('geometry')
    return mismatches


def compare_observations(before, after, goal):
    require(runtime_equal(before['runtime'], after['runtime']), 'Runtime mismatch')
    b, a = before['measurements'], after['measurements']
    require(bool(b) and [(m['viewport'], m['state']) for m in b] ==
            [(m['viewport'], m['state']) for m in a], 'Measured states differ')
    old, new = ({c['id']: c for c in r['checks']} for r in (before, after))
    require(len(old) == len(before['checks']) and len(new) == len(after['checks'])
            and set(old) == set(new), 'Check coverage differs')
    require(all(old[k]['expected'] == new[k]['expected'] for k in old),
            'Check expectations differ')
    require(all(c['status'] in ('pass', 'fail') for c in [*old.values(), *new.values()]),
            'Blocked checks cannot establish an effect')
    old_clips = [m['geometry']['clipping_count'] for m in b]
    new_clips = [m['geometry']['clipping_count'] for m in a]
    inventory_same = all(images(x['geometry']) == images(y['geometry']) for x, y in zip(b, a))
    repaired = sorted(k for k in old if old[k]['status'] == 'fail' and new[k]['status'] == 'pass')
    regressions = sorted(k for k in old if old[k]['status'] == 'pass' and new[k]['status'] != 'pass')
    remaining = sorted(k for k in new if new[k]['status'] != 'pass')
    clip_regressions = any(x > y for x, y in zip(new_clips, old_clips))
    target_met = (sum(old_clips) > 0 and sum(new_clips) == 0 if goal == 'confirmed_clipping'
                  else bool(repaired) and not remaining)
    supported = target_met and not remaining and not regressions and not clip_regressions and inventory_same
    return {'outcome': 'hypothesis_supported_in_measured_states' if supported else 'not_supported',
            'clipping_before': sum(old_clips), 'clipping_after': sum(new_clips),
            'clipping_per_state': new_clips, 'repaired_checks': repaired,
            'regressions': regressions, 'remaining_checks': remaining,
            'clipping_increased': clip_regressions, 'image_inventory_unchanged': inventory_same}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('project', 'run', 'report', 'contract', 'manifest', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--trusted-local', action='store_true')
    parser.add_argument('--chromium')
    args = parser.parse_args()
    result = {'schema': SCHEMA, 'completion_allowed': False}
    output_ready = False
    try:
        require(args.trusted_local, 'Explicit authorization for reviewed synthetic local code required')
        lens.directory(args.output, private=True)
        for path in (args.project, args.run, Path(__file__).resolve().parents[1]):
            lens.separate(args.output, path)
        require(not any(args.output.iterdir()), 'Empty output directory required')
        output_ready = True
        raw = read_regular(args.manifest, limit=65536)
        spec = manifest(json.loads(raw))
        reference, report_hash = repair.load_report(args.report)
        repair.require_repair_baseline(reference, spec['goal'] == 'confirmed_clipping')
        if spec['goal'] == 'confirmed_clipping':
            require(any(m['geometry']['clipping_count'] for m in reference['measurements']),
                    'Confirmed clipping observations required')
        else:
            require(reference['outcome'] == 'fail', 'Failed check baseline required')
        contract_raw = read_regular(args.contract, limit=65536)
        contract = lens.filter_contract(json.loads(contract_raw))
        require(digest(contract_raw) == reference['contract_sha256'], 'Contract hash mismatch')
        data, integrity = lens.snapshot(args.project, args.run)
        require(integrity == reference['integrity'], 'Reference is stale or belongs to another RUN')
        result.update(reference_report_sha256=report_hash, reference_integrity=integrity,
                      contract_sha256=digest(contract_raw), manifest_sha256=digest(raw),
                      manifest=spec, variants={})
        baseline = None
        for v in [None, *spec['variants']]:
            name = 'baseline' if v is None else v['id']
            bundle = data if v is None else bundle_variant(data, v)
            target = args.output / name
            target.mkdir(mode=0o700)
            observations = lens.evaluate(bundle, contract, args.chromium, target, diagnosis=True)
            record = {'schema': 'MORPHE-counterfactual-observations-v2', 'completion_allowed': False,
                      'intervention': v, 'bundle_sha256': {k: digest(b) for k, b in bundle.items()},
                      'observations': observations}
            with (target / 'observations.json').open('x', encoding='utf-8') as handle:
                json.dump(record, handle, indent=2, ensure_ascii=True)
                handle.write('\n')
            if v is None:
                mismatches = baseline_mismatches(reference, observations)
                result['baseline_mismatches'] = mismatches
                require(not mismatches, 'Baseline replay differs from recorded evidence: '
                        + ', '.join(mismatches))
                baseline = observations
                result['baseline_reproduced'] = True
            else:
                result['variants'][name] = compare_observations(baseline, observations, spec['goal'])
        _, after = lens.snapshot(args.project, args.run)
        require(after == integrity, 'Original changed during counterfactual evaluation')
        result['original_unchanged'] = True
        result['outcome'] = ('hypothesis_supported_in_measured_states'
                             if any(v['outcome'] == 'hypothesis_supported_in_measured_states'
                                    for v in result['variants'].values()) else 'not_supported')
        result['limits'] = ['Maintainer-selected interventions in a trusted synthetic in-memory bundle.',
                            'No CSS declaration provenance or automatic hypothesis discovery.',
                            'Not official LENS candidate evidence, a repair authorization or a launcher acceptance.',
                            'Complete accessibility and independent visual review remain pending.']
    except Exception as exc:
        result.update(outcome='blocked', error=str(exc))
    if output_ready:
        try:
            with (args.output / 'summary.json').open('x', encoding='utf-8') as handle:
                json.dump(result, handle, indent=2, ensure_ascii=True)
                handle.write('\n')
        except OSError as exc:
            result.update(outcome='blocked', error=str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return {'hypothesis_supported_in_measured_states': 0, 'not_supported': 1, 'blocked': 2}[result['outcome']]


if __name__ == '__main__':
    raise SystemExit(main())
