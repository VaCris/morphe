"""Experimental role-based realization evaluator. No browser or write authority.

Measurements must come from a separately reviewed collector. This module does
not attest their origin, extract contracts from prose or judge creative quality.
"""
import math
import re

SCHEMA = 'MORPHE-realization-contract-v1'
RELATIONS = ('left-of', 'right-of', 'above', 'below')
TOL = 1.0


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact(value, keys, label):
    require(isinstance(value, dict) and set(value) == set(keys.split()),
            label + ': invalid fields')


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def viewport(value):
    return (isinstance(value, list) and len(value) == 2 and
            all(type(x) is int for x in value) and
            240 <= value[0] <= 2560 and 240 <= value[1] <= 2160)


def validate_contract(contract):
    exact(contract, 'schema viewports target composition nav_min_height initial_cta_widths reduced_motion', 'Contract')
    require(contract['schema'] == SCHEMA, 'Unsupported contract schema')
    views = contract['viewports']
    require(isinstance(views, list) and 1 <= len(views) <= 8 and
            all(viewport(v) for v in views) and len({v[0] for v in views}) == len(views),
            'One to eight unique viewport widths required')
    require(isinstance(contract['target'], str) and
            re.fullmatch(r'#[A-Za-z][A-Za-z0-9_-]{0,79}', contract['target']),
            'Expected bounded internal fragment')
    heights = contract['nav_min_height']
    require(heights is None or type(heights) is int and 1 <= heights <= 128,
            'Invalid navigation height')
    cta = contract['initial_cta_widths']
    require(isinstance(cta, list) and all(type(w) is int and w in {v[0] for v in views} for w in cta)
            and len(cta) == len(set(cta)), 'Invalid CTA width coverage')
    require(type(contract['reduced_motion']) is bool, 'Expected reduced_motion boolean')
    comp = contract['composition']
    if comp is not None:
        exact(comp, 'breakpoint wide narrow min_gutter_px', 'Composition')
        require(type(comp['breakpoint']) is int and 240 <= comp['breakpoint'] <= 2560
                and comp['wide'] in RELATIONS and comp['narrow'] in RELATIONS
                and type(comp['min_gutter_px']) is int and 0 <= comp['min_gutter_px'] <= 128,
                'Invalid composition relationship')
    return contract


def rect(value):
    exact(value, 'left right top bottom width height', 'Rectangle')
    require(all(number(v) for v in value.values()) and value['width'] >= 0 and value['height'] >= 0
            and abs(value['right'] - value['left'] - value['width']) <= .01
            and abs(value['bottom'] - value['top'] - value['height']) <= .01,
            'Invalid rectangle geometry')
    return value


def positive(r):
    return r['width'] > 0 and r['height'] > 0


def contained(r, left, top, right, bottom):
    return (positive(r) and r['left'] >= left - TOL and r['top'] >= top - TOL
            and r['right'] <= right + TOL and r['bottom'] <= bottom + TOL)


def box(value):
    if value is None:
        return None
    exact(value, 'rect display count', 'Composition role')
    require(type(value['count']) is int and 1 <= value['count'] <= 5000 and
            isinstance(value['display'], str), 'Invalid role observation')
    return rect(value['rect']) if value['count'] == 1 and value['display'] != 'none' else None


def relation(a, b, name):
    if name in ('right-of', 'below'):
        a, b = b, a
    if name in ('left-of', 'right-of'):
        return (a['right'] <= b['left'] + TOL and
                min(a['bottom'], b['bottom']) > max(a['top'], b['top']))
    return a['bottom'] <= b['top'] + TOL


def evaluate(contract, rows):
    """Recompute checks from role measurements, not recorded verdicts.

    Initial viewport height is an explicit measurement input. Direct activation
    and hit-test booleans are collector observations, not inferred from geometry.
    """
    validate_contract(contract)
    require(isinstance(rows, list) and len(rows) == len(contract['viewports']), 'Incomplete viewport coverage')
    checks, advisories = [], []
    for row, expected_view in zip(rows, contract['viewports']):
        exact(row, 'viewport geometry observations target activation visual_height', 'Measurement')
        require(row['viewport'] == expected_view, 'Viewport mismatch or order changed')
        w, h = expected_view
        g, ob, target, action = (row[k] for k in ('geometry', 'observations', 'target', 'activation'))
        require(isinstance(g, dict) and all(number(g.get(k)) and g[k] > 0 for k in ('layout','document','visual','scale')),
                'Missing or invalid viewport geometry')
        require(all(type(g.get(k)) is int and g[k] >= 0 for k in ('nodes','scanned','broken_images','clipping_count'))
                and g['nodes'] == g['scanned'] <= 5000, 'Incomplete geometry scan')
        vh = row['visual_height']
        require(number(vh) and vh > 0, 'Invalid visual height')
        exact(ob, 'nav links primary target_count scroll_behavior reduced split', 'Role observations')
        require(type(ob['target_count']) is int and 0 <= ob['target_count'] <= 5000
                and type(ob['reduced']) is bool and isinstance(ob['scroll_behavior'], str), 'Invalid observations')
        nav = rect(ob['nav'])
        links = ob['links']
        require(isinstance(links, list) and len(links) <= 128, 'Invalid navigation inventory')
        outside, small = [], []
        for link in links:
            exact(link, 'label href rect within', 'Navigation link')
            require(isinstance(link['label'], str) and isinstance(link['href'], str), 'Invalid link identity')
            r = rect(link['rect'])
            if not contained(r, max(nav['left'],0), max(nav['top'],0), min(nav['right'],g['visual']), min(nav['bottom'],vh)):
                outside.append(link['label'])
            if contract['nav_min_height'] is not None and r['height'] < contract['nav_min_height'] - TOL:
                small.append(link['label'])
        primary = ob['primary']
        exact(primary, 'rect href fully_visible center_hit', 'Primary action')
        require(isinstance(primary['href'], str) and type(primary['center_hit']) is bool, 'Invalid primary observation')
        initial = contained(rect(primary['rect']), 0, 0, g['visual'], vh) and primary['center_hit']
        exact(action, 'focused stable', 'Activation')
        require(all(type(x) is bool for x in action.values()), 'Invalid activation observations')
        visible = False
        if target is not None:
            exact(target, 'top bottom left right header_bottom visible_height visible_width scroll_y heading_visible', 'Target')
            require(all(number(target[k]) for k in ('top','bottom','left','right','header_bottom','visible_height','visible_width','scroll_y'))
                    and target['visible_height'] > 0 and target['visible_width'] > 0 and target['header_bottom'] >= 0,
                    'Invalid target geometry')
            visible = (target['right'] > target['left'] and target['bottom'] > target['top'] and
                       target['top'] >= target['header_bottom'] - TOL and target['bottom'] <= target['visible_height'] + TOL
                       and target['left'] >= -TOL and target['right'] <= target['visible_width'] + TOL)
        def add(ident, passed, observed, expected):
            checks.append({'viewport':expected_view, 'id':ident, 'status':'pass' if passed else 'fail',
                           'observed':observed, 'expected':expected})
        add('viewport', abs(g['layout']-w)<=TOL and abs(g['scale']-1)<.01, g['layout'], w)
        add('overflow', g['document']<=w+TOL, g['document'], w)
        add('images_loaded', g['broken_images']==0, g['broken_images'], 0)
        add('nav_bounds', positive(nav) and bool(links) and not outside, outside, [])
        if contract['reduced_motion']:
            add('reduced_motion', ob['reduced'] and ob['scroll_behavior']=='auto', ob['scroll_behavior'], 'auto')
        comp = contract['composition']
        if comp is not None:
            boxes = ob['split']
            exact(boxes, 'wrapper copy media', 'Composition observations')
            wrapper, a, b = (box(boxes[k]) for k in ('wrapper','copy','media'))
            valid = all(x is not None and positive(x) for x in (wrapper,a,b))
            mode = comp['wide'] if w >= comp['breakpoint'] else comp['narrow']
            add('selector_applicability', wrapper is not None, 0 if boxes['wrapper'] is None else boxes['wrapper']['count'], 1)
            add('planned_geometry', valid and relation(a,b,mode), boxes, mode)
            gutter = comp['min_gutter_px']
            add('hero_gutters', valid and all(x['left']>=gutter-TOL and x['right']<=w-gutter+TOL for x in (a,b)), boxes, gutter)
        if contract['nav_min_height'] is not None:
            add('promised_nav_height', bool(links) and not small, small, [])
        if w in contract['initial_cta_widths']:
            add('promised_initial_cta', initial, primary, True)
        add('primary_anchor', primary['href']==contract['target'] and ob['target_count']==1 and
            action['focused'] and action['stable'] and visible, {**action,'target':target}, 'Visible target after focused activation')
        advisories.append({'viewport':expected_view, 'initial_cta_visible_and_hit':initial,
                           'initial_cta_required':w in contract['initial_cta_widths'],
                           'clipping_candidates':g['clipping_count']})
    return {'schema':'MORPHE-realization-evaluation-v1', 'completion_allowed':False,
            'write_authorized':False, 'outcome':'pass' if all(c['status']=='pass' for c in checks) else 'fail',
            'checks':checks, 'advisories':advisories,
            'limits':['Offline role measurements; origin and completeness beyond supplied scan not attested.',
                      'Geometry is not semantic, accessibility, creative or production approval.']}


def compare(contract, before, after):
    """Compare recomputed results on identical declared coverage; never authorize repair."""
    old, new = evaluate(contract,before), evaluate(contract,after)
    key = lambda c: (tuple(c['viewport']),c['id'])
    left, right = ({key(c):c['status'] for c in report['checks']} for report in (old,new))
    require(left.keys()==right.keys(), 'Noncomparable check coverage')
    repaired = [{'viewport':list(k[0]),'id':k[1]} for k in left if left[k]=='fail' and right[k]=='pass']
    regressed = [{'viewport':list(k[0]),'id':k[1]} for k in left if left[k]=='pass' and right[k]=='fail']
    losses = []
    for a,b in zip(old['advisories'],new['advisories']):
        if a['initial_cta_visible_and_hit'] and not b['initial_cta_visible_and_hit']:
            losses.append({'viewport':a['viewport'],'id':'initial_cta_visibility_lost','required':b['initial_cta_required']})
        if b['clipping_candidates'] > a['clipping_candidates']:
            losses.append({'viewport':a['viewport'],'id':'clipping_candidates_increased'})
    return {'schema':'MORPHE-realization-comparison-v1','completion_allowed':False,'write_authorized':False,
            'repaired':repaired,'regressions':regressed,'advisory_losses':losses,
            'remaining_failures':sum(c['status']=='fail' for c in new['checks']),
            'limits':'Comparison of supplied measurements only; no authenticity, runtime parity or repair authorization.'}
