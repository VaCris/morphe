"""Read-only, bounded hypothesis proposals from measured LENS diagnostics."""
import argparse
import json
import math
import re
from pathlib import Path

from lab import counterfactual as cf, repair
from lab.functional import require

SCHEMA = 'MORPHE-hypotheses-v1'
SAFE_NAME = re.compile(r'[a-zA-Z][a-zA-Z0-9_-]{0,79}')
PX = re.compile(r'-?(?:\d+(?:\.\d+)?|\.\d+)px')


def px(value):
    if not isinstance(value, str) or not PX.fullmatch(value):
        return None
    number = float(value[:-2])
    return number if math.isfinite(number) else None


def selector(node):
    """Use one observed simple selector; never invent a selector or target roots."""
    if node['tag'] in ('html', 'body'):
        return None
    ident = node['id']
    if SAFE_NAME.fullmatch(ident):
        return '#' + ident
    classes = node['class_name'].split()
    if len(classes) == 1 and SAFE_NAME.fullmatch(classes[0]):
        return '.' + classes[0]
    return None


def crosses(child, parent):
    return (child['rect']['left'] < parent['rect']['left'] - 1
            or child['rect']['right'] > parent['rect']['right'] + 1)


def propose(report, confirmed_clipping=False):
    repair.require_repair_baseline(report, confirmed_clipping)
    return _propose(report, confirmed_clipping)


def propose_experimental_geometry(observations):
    """Use measured in-memory geometry, not a synthetic official CORE report."""
    from lab import progress
    failures = progress.validate_observations(observations)
    require(bool(failures) and all(k.endswith(progress.GEOMETRIC) for k in failures),
            'Experimental proposals require failed geometry checks only')
    require(not observations['denied_requests'] and all(
        m['geometry']['clipping_count'] == m['geometry']['broken_images'] == 0
        for m in observations['measurements']), 'Experimental baseline requires separate review')
    return _propose(observations, False)


def _propose(report, confirmed_clipping):
    failures = [c['id'] for c in report['checks'] if c['status'] != 'pass']
    goal = 'confirmed_clipping' if confirmed_clipping else 'failed_checks'
    result = {'schema': SCHEMA, 'completion_allowed': False, 'goal': goal,
              'outcome': 'no_hypothesis', 'manifest': None, 'hypotheses': [],
              'limits': ['Heuristic proposals, not verified causes or permission to edit.',
                         'Simple observed selectors can match additional elements.',
                         'At most four distinct interventions; bounded diagnostic samples may omit causes.',
                         'Counterfactual evaluation and independent review remain required.']}
    # Never present a CSS-only hypothesis as sufficient for semantic/functional faults.
    if any(not k.endswith(('.viewport', '.overflow')) for k in failures):
        result['reason'] = 'unsupported_failed_checks'
        return result
    if goal == 'confirmed_clipping':
        require(any(m['geometry']['clipping_count'] > 0 for m in report['measurements']),
                'Positive clipping evidence required')
    candidates = {}

    def add(node, prop, value, rule, state, observed):
        target = selector(node)
        if target is None:
            return
        key = (target, prop, value)
        if key not in candidates:
            candidates[key] = {'selector': target, 'property': prop, 'value': value,
                               'rule': rule, 'states': set(), 'example': observed}
        candidates[key]['states'].add(state)

    measured = 0
    for index, m in enumerate(report['measurements']):
        d = m.get('diagnosis')
        if not d or d.get('schema') != 'LENS-diagnosis-v1':
            continue
        g = d.get('geometry')
        if not g:
            continue
        require(g['nodes'] == g['scanned'], 'Incomplete diagnostic DOM scan')
        measured += 1
        state = (tuple(m['viewport']), index, m['state'])
        width = m['viewport'][0]
        samples = g['clipping_samples'] if confirmed_clipping else g['edge_samples']
        for sample in samples:
            chain = sample['ancestor_chain']['entries']
            if confirmed_clipping and not sample.get('x'):
                continue
            for node, parent in zip(chain, chain[1:]):
                style = node['style']
                left, right = px(style['marginLeft']), px(style['marginRight'])
                if not crosses(node, parent):
                    continue
                observed = {'node': node, 'parent': parent, 'viewport': list(state[0]),
                            'state': m['state']}
                if confirmed_clipping:
                    if left is not None and right is not None and (left > 1 or right > 1):
                        add(node, 'margin-inline', '0', 'positive_margin_at_clipped_boundary',
                            state, observed)
                    continue
                if node['rect']['left'] >= -1 and node['rect']['right'] <= width + 1:
                    continue
                if left is not None and right is not None and (left < -1 or right < -1):
                    add(node, 'margin-inline', '0', 'negative_margin_at_viewport_boundary',
                        state, observed)
                if (parent['style']['display'] in ('flex', 'inline-flex', 'grid', 'inline-grid')
                        and style['minWidth'] == 'auto'
                        and node['rect']['width'] > parent['rect']['width'] + 1):
                    add(node, 'min-width', '0', 'automatic_minimum_at_flex_grid_boundary',
                        state, observed)
    result['diagnostic_states'] = measured
    if not candidates:
        result['reason'] = 'no_supported_signal' if measured else 'no_diagnostic_geometry'
        return result
    ordered = sorted(candidates.values(),
                     key=lambda item: (-len(item['states']), item['selector'], item['property'], item['value']))
    variants = []
    for index, item in enumerate(ordered[:4], 1):
        v = {'id': 'hypothesis-' + str(index), **{k: item[k] for k in ('selector', 'property', 'value')}}
        variants.append(v)
        result['hypotheses'].append({'intervention': v, 'rule': item['rule'],
                                     'distinct_state_support': len(item['states']),
                                     'example': item['example'],
                                     'causal_status': 'not_established'})
    result.update(outcome='proposed', manifest=cf.manifest({'goal': goal, 'variants': variants}),
                  distinct_candidates=len(ordered), truncated=len(ordered) > 4)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--confirmed-clipping', action='store_true')
    args = parser.parse_args()
    try:
        report, report_hash = repair.load_report(args.report)
        result = propose(report, args.confirmed_clipping)
        result['source_report_sha256'] = report_hash
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        result = {'schema': SCHEMA, 'completion_allowed': False, 'outcome': 'blocked',
                  'error': str(exc), 'manifest': None}
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return {'proposed': 0, 'no_hypothesis': 1, 'blocked': 2}[result['outcome']]


if __name__ == '__main__':
    raise SystemExit(main())
