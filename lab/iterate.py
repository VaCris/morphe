"""Bounded experimental search over in-memory CSS; never authorizes materialization."""
from lab import counterfactual as cf, hypotheses, progress
from lab.functional import FILES, digest, require

SCHEMA = 'MORPHE-iteration-v1'
ADVANCES = ('partial_progress', 'complete_in_measured_states')


def record(data, observations):
    require(set(data) == set(FILES) and all(isinstance(b, bytes) for b in data.values()),
            'Exactly three immutable source files required')
    return {'schema': progress.RECORD_SCHEMA, 'completion_allowed': False,
            'bundle_sha256': {k: digest(v) for k, v in data.items()},
            'observations': observations}


def search(data, baseline, evaluate, max_rounds=3, max_evaluations=8):
    """evaluate(bundle, label) renders a fresh variant and preserves its evidence.

    Only trusted reviewed synthetic bundles. The caller supplies the baseline
    measurement and must establish its provenance and original source integrity.
    """
    require(type(max_rounds) is int and 1 <= max_rounds <= 4, 'Round limit must be 1 to 4')
    require(type(max_evaluations) is int and 1 <= max_evaluations <= 16,
            'Evaluation limit must be 1 to 16')
    require(len(data['style.css']) <= 2 * 1024 * 1024, 'CSS exceeds LENS file limit')
    root = record(data, baseline)
    progress.compare_records(root, root)
    current = root
    bundle = dict(data)
    result = {'schema': SCHEMA, 'completion_allowed': False,
              'execution': 'maintainer_no_model', 'materialization': 'not_authorized',
              'write_authorized': False, 'initial_bundle_sha256': root['bundle_sha256'],
              'max_rounds': max_rounds, 'max_evaluations': max_evaluations,
              'rounds': [], 'evaluations': 0, 'selected': [],
              'limits': ['Greedy bounded experimental search, not exhaustive or globally optimal.',
                         'Only zero-clipping geometric baselines and supported CSS hypotheses.',
                         'No live source authentication, persistent edits, approval or deployment.']}
    seen = {root['bundle_sha256']['style.css']}
    applied = set()
    outcome = None
    if not progress.validate_observations(baseline):
        outcome = 'no_repair_needed_in_measured_states'
    for number in range(1, max_rounds + 1):
        if outcome is not None:
            break
        if result['evaluations'] >= max_evaluations:
            outcome = 'evaluation_limit_reached'
            break
        proposal = hypotheses.propose_experimental_geometry(current['observations'])
        round_record = {'round': number, 'parent_bundle_sha256': current['bundle_sha256'],
                        'proposal': proposal, 'variants': [], 'selected': None}
        result['rounds'].append(round_record)
        if proposal['outcome'] == 'no_hypothesis':
            outcome = 'abstained'
            break
        require(proposal['outcome'] == 'proposed', 'Unexpected hypothesis outcome')
        manifest = cf.manifest(proposal['manifest'])
        options = []
        for rank, v in enumerate(manifest['variants']):
            if result['evaluations'] >= max_evaluations:
                break
            key = (v['selector'], v['property'], v['value'])
            if key in applied:
                round_record['variants'].append({'intervention': v, 'outcome': 'already_applied'})
                continue
            candidate = cf.bundle_variant(bundle, v)
            css_hash = digest(candidate['style.css'])
            if css_hash in seen:
                round_record['variants'].append({'intervention': v, 'outcome': 'duplicate_bundle'})
                continue
            require(len(candidate['style.css']) <= 2 * 1024 * 1024, 'CSS exceeds LENS file limit')
            seen.add(css_hash)
            label = f'round-{number}-{v["id"]}'
            result['evaluations'] += 1
            observed = evaluate(dict(candidate), label)
            measured = record(candidate, observed)
            step = progress.compare_records(current, measured)
            from_root = progress.compare_records(root, measured)
            trial = {'intervention': v, 'label': label, 'outcome': step['outcome'],
                     'bundle_sha256': measured['bundle_sha256'],
                     'step': step, 'from_root': from_root}
            round_record['variants'].append(trial)
            if step['outcome'] in ADVANCES and from_root['outcome'] in ADVANCES:
                # Fewer remaining checks first; equal progress retains proposal rank.
                options.append((step['after_failed'], rank, key, v, candidate, measured, label))
        if not options:
            outcome = ('evaluation_limit_reached' if result['evaluations'] >= max_evaluations
                       else 'no_progress')
            break
        _, _, key, v, bundle, current, label = min(options, key=lambda item: item[:2])
        applied.add(key)
        choice = {'intervention': v, 'label': label, 'bundle_sha256': current['bundle_sha256'],
                  'remaining_checks': progress.validate_observations(current['observations'])}
        round_record['selected'] = choice
        result['selected'].append(choice)
        if not choice['remaining_checks']:
            require(progress.compare_records(root, current)['outcome'] == 'complete_in_measured_states',
                    'Final root comparison did not establish complete progress')
            outcome = 'complete_in_measured_states'
            break
    if outcome is None:
        outcome = ('evaluation_limit_reached' if result['evaluations'] >= max_evaluations
                   else 'round_limit_reached')
    result.update(outcome=outcome, final_bundle_sha256=current['bundle_sha256'],
                  remaining_checks=progress.validate_observations(current['observations']),
                  final_comparison=progress.compare_records(root, current))
    return result
