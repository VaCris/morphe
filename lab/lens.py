"""LENS v1: maintainer-only local synthetic rendered evidence, not an approval gate."""
import argparse
import json
import os
from importlib.metadata import version
from pathlib import Path
from urllib.parse import quote

from core import binding
from lab import lens_diagnosis
from lab.functional import FILES, Checks, digest, read_regular, require

ORIGIN = 'http://morphe.invalid/'
VIEWPORTS = ((1440, 900), (390, 844), (320, 568))
TYPES = {'.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript',
         '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg',
         '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif',
         '.avif': 'image/avif'}
CSP = ("default-src 'none'; script-src 'self' 'unsafe-inline'; "
       "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
       "font-src 'none'; connect-src 'none'; frame-src 'none'; "
       "object-src 'none'; worker-src 'none'; base-uri 'none'; form-action 'none'")
PENDING = ['art direction and design quality', 'complete accessibility and contrast',
           'semantic plan alignment', 'asset rights', 'production HTTP delivery',
           'independent review and any untested interactions']


def directory(path, private=False):
    require(path.is_absolute() and path.resolve() == path and path.is_dir(),
            'Canonical directory required')
    require(path.stat().st_uid == os.getuid(), 'Directory must be user-owned')
    if private:
        require(not path.stat().st_mode & 0o077, 'Directory must be private')


def separate(a, b):
    require(not a.is_relative_to(b) and not b.is_relative_to(a),
            'Project, RUN and evidence must be separate')


def asset_path(project, name):
    path = Path(name)
    require(isinstance(name, str) and path.parts and not path.is_absolute()
            and path.as_posix() == name
            and all(not part.startswith('.') for part in path.parts),
            'Expected visible project-relative protected path')
    result = project / path
    require(result.resolve() == result and not result.is_symlink(),
            'Protected symlink or noncanonical path')
    return result


def snapshot(project, run, *, approved_contract_digest=None):
    directory(project)
    directory(run, private=True)
    separate(project, run)
    require(binding.lookup(project) == run, 'Exact authorized RUN required')
    raw = read_regular(run / 'state.json')
    state = json.loads(raw)
    expected_version = 6 if approved_contract_digest is None else 7
    require(state.get('version') == expected_version and state.get('project') == str(project)
            and state.get('entry') == 'index.html', 'Unsupported CORE state or entry')
    require(state.get('capability_mode') == 'implementation'
            and state.get('state') in ('checked', 'reviewed', 'candidate_pending_external_review')
            and state.get('blockers') == []
            and (state.get('qa') or {}).get('status') == 'no_static_errors',
            'Checked implementation without blockers required')
    if expected_version == 7:
        from lab import contract_review
        contract_review.assert_approved(state, run)
        require(state['contract_review']['approval']['digest'] == approved_contract_digest,
                'Approved contract digest mismatch')
        require(not (state.get('review') or {}).get('blocking_findings'),
                'Unresolved review findings')
    require(set(state.get('files', [])) == set(FILES), 'Exactly three declared files required')
    data = {name: read_regular(project / name) for name in FILES}
    files = {name: digest(value) for name, value in data.items()}
    protected = {}
    total = sum(map(len, data.values()))
    roots = state.get('protect')
    require(isinstance(roots, list), 'Invalid protected roots')
    for name in roots:
        root = asset_path(project, name)
        require(root.exists(), 'Missing protected root')
        # Enumerate only the declared protected tree, with a bounded inventory.
        entries = [root]
        if root.is_dir():
            for path in root.rglob('*'):
                entries.append(path)
                require(len(entries) <= 128, 'Protected tree exceeds inventory limit')
        for path in entries:
            key = path.relative_to(project).as_posix()
            asset_path(project, key)
            require(key not in files, 'Protected and declared paths overlap')
            if key in protected:
                continue
            require(len(protected) < 128, 'Protected inventory exceeds limit')
            if path.is_dir():
                protected[key] = 'directory'
            else:
                require(path.suffix.lower() in TYPES and TYPES[path.suffix.lower()].startswith('image/'),
                        'Only protected local image files are supported')
                value = read_regular(path)
                total += len(value)
                require(total <= 16 * 1024 * 1024, 'Bundle exceeds byte limit')
                data[key] = value
                protected[key] = digest(value)
    require(state.get('checked') == {'files': files, 'protected': protected}
            and state.get('protected_baseline') == protected,
            'Source or protected inputs differ from checked fingerprints')
    integrity = {'state_sha256': digest(raw), 'files': files, 'protected': protected,
                 'core_state': state['state']}
    if expected_version == 7:
        integrity.update(protocol_version=7, approval_digest=approved_contract_digest)
    return data, integrity


def filter_contract(raw):
    """Explicit maintainer contract, never inferred from arbitrary page markup."""
    require(isinstance(raw, dict) and set(raw) == {'initial', 'states'},
            'Expected initial and states in filter contract')
    states = raw['states']
    require(isinstance(states, dict) and 2 <= len(states) <= 12
            and isinstance(raw['initial'], str) and raw['initial'] in states,
            'Expected two to twelve filter states and a valid initial state')
    for name, items in states.items():
        require(isinstance(name, str) and 0 < len(name.strip()) <= 120
                and isinstance(items, list) and len(items) <= 128
                and all(isinstance(x, str) and 0 < len(x.strip()) <= 200 for x in items)
                and len(set(items)) == len(items), 'Invalid filter labels or items')
    universe = set().union(*(set(items) for items in states.values()))
    require(universe and len(universe) <= 128 and set(states[raw['initial']]) == universe,
            'Initial state must contain all contract items')
    return raw


GEOMETRY = """() => {
    const root = document.documentElement;
    const nodes = [...document.querySelectorAll('body *')];
    const visible = el => {
        const r = el.getBoundingClientRect(), s = getComputedStyle(el);
        return r.width > 0 && r.height > 0 && s.visibility !== 'hidden'
            && s.visibility !== 'collapse';
    };
    const label = el => ({
        tag: el.tagName.toLowerCase(), id: el.id,
        class_name: el.getAttribute('class') || '',
        text: (el.textContent || '').trim().slice(0, 80)
    });
    const rect = el => {
        const r = el.getBoundingClientRect();
        return {x:r.x, y:r.y, width:r.width, height:r.height};
    };
    const clipping = [], scroll = [], images = [];
    let clippingCount = 0;
    for (const el of nodes.slice(0, 5000)) {
        if (!visible(el)) continue;
        const s = getComputedStyle(el), r = el.getBoundingClientRect();
        if (['auto','scroll'].includes(s.overflowX) && el.scrollWidth > el.clientWidth + 1) {
            scroll.push({...label(el), ...rect(el), scroll_width:el.scrollWidth,
                         client_width:el.clientWidth});
        }
        if (el.tagName === 'IMG') {
            images.push({...label(el), ...rect(el), src:el.getAttribute('src'),
                         natural_width:el.naturalWidth, natural_height:el.naturalHeight,
                         complete:el.complete, object_fit:s.objectFit, alt:el.getAttribute('alt')});
        }
        if (!el.matches('img,svg,button,input,select,textarea,a,td,th,h1,h2,h3,p,span')) continue;
        for (let p = el.parentElement; p; p = p.parentElement) {
            const ps = getComputedStyle(p), pr = p.getBoundingClientRect();
            const left = pr.left + p.clientLeft, top = pr.top + p.clientTop;
            const right = left + p.clientWidth, bottom = top + p.clientHeight;
            const x = ['hidden','clip'].includes(ps.overflowX) && (r.left < left-1 || r.right > right+1);
            const y = ['hidden','clip'].includes(ps.overflowY) && (r.top < top-1 || r.bottom > bottom+1);
            if (x || y) {
                clippingCount++;
                if (clipping.length < 100) clipping.push({element:label(el), ancestor:label(p),
                    element_rect:rect(el), ancestor_rect:rect(p), x, y});
                break;
            }
        }
    }
    return {layout:innerWidth, document:root.scrollWidth, height:root.scrollHeight,
            visual:visualViewport.width, scale:visualViewport.scale,
            nodes:nodes.length, scanned:Math.min(nodes.length,5000),
            clipping_count:clippingCount, clipping_candidates:clipping,
            scroll_regions:scroll.slice(0,100), scroll_region_count:scroll.length,
            images:images.slice(0,100), image_count:images.length,
            broken_images:images.filter(i => !i.complete || !i.natural_width).length};
}"""


def geometry(page, width, checks, prefix):
    observed = page.evaluate(GEOMETRY)
    checks.add(prefix + '.viewport', abs(observed['layout'] - width) <= 1
               and abs(observed['scale'] - 1) < .01, observed['layout'], width)
    checks.add(prefix + '.overflow', observed['document'] <= width + 1,
               observed['document'], width)
    checks.add(prefix + '.images_loaded', observed['broken_images'] == 0
               if observed['scanned'] == observed['nodes'] else None,
               observed['broken_images'], 0)
    # A crop can be intentional; never silently turn a heuristic into a failure.
    return observed


def button(page, name):
    return page.get_by_role('button', name=name, exact=True)


def filter_state(page, contract, name, checks, prefix):
    states = contract['states']
    observed = {}
    for label in states:
        item = button(page, label)
        if item.count() == 1 and item.is_visible():
            observed[label] = item.evaluate("""el => ({
                native:el.tagName === 'BUTTON',
                pressed:el.getAttribute('aria-pressed'),
                selected:el.getAttribute('aria-selected')
            })""")
        else:
            observed[label] = None
    valid = all(value and value['native'] and value['pressed'] == ('true' if label == name else 'false')
                and value['selected'] is None for label, value in observed.items())
    checks.add(prefix + '.selection', valid, observed, name)
    counts = {}
    for label in sorted(set().union(*(set(items) for items in states.values()))):
        counts[label] = sum(item.is_visible() for item in page.get_by_text(label, exact=True).all())
    expected = {label: int(label in states[name]) for label in counts}
    checks.equal(prefix + '.items', counts, expected)


def evaluate(data, contract=None, executable=None, capture=None, diagnosis=False):
    from playwright.sync_api import sync_playwright
    checks = Checks()
    measurements, screenshots, errors, denied = [], [], [], []
    resources = {ORIGIN + quote(name, safe='/'): (TYPES[Path(name).suffix.lower()], value)
                 for name, value in data.items()}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=executable, headless=True)
        try:
            for width, height in VIEWPORTS:
                mobile = width < 600
                context = browser.new_context(viewport={'width': width, 'height': height},
                    is_mobile=mobile, has_touch=mobile, device_scale_factor=1,
                    offline=True, service_workers='block', accept_downloads=False,
                    reduced_motion='reduce')
                try:
                    def route_request(route):
                        resource = resources.get(route.request.url)
                        if route.request.method == 'GET' and resource:
                            mime, body = resource
                            route.fulfill(status=200, content_type=mime, body=body,
                                          headers={'Content-Security-Policy': CSP})
                        else:
                            denied.append(route.request.url)
                            route.abort()
                    context.route('**/*', route_request)
                    context.route_web_socket('**/*', lambda socket: socket.close())
                    page = context.new_page()
                    page.set_default_timeout(3000)
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.on('dialog', lambda dialog: dialog.dismiss())
                    page.goto(ORIGIN + 'index.html', wait_until='load', timeout=5000)
                    states = [None] if contract is None else [
                        contract['initial'], *(name for name in contract['states']
                        if name != contract['initial']), contract['initial']]
                    for index, name in enumerate(states):
                        prefix = f'{width}.{index}'
                        if index:
                            item = button(page, name)
                            # Direct focus tests activation, not complete Tab navigation.
                            reachable = item.count() == 1 and item.is_visible()
                            checks.add(prefix + '.control_present', reachable, name)
                            if reachable:
                                item.focus(timeout=3000)
                                focused = item.evaluate('el => el === document.activeElement')
                                checks.add(prefix + '.focus', focused, name)
                                item.press('Enter' if index % 2 else 'Space', timeout=3000)
                        if contract is not None:
                            filter_state(page, contract, name, checks, prefix)
                        observed = geometry(page, width, checks, prefix)
                        measurements.append({'viewport': [width, height], 'state': name,
                                             'geometry': observed})
                        if diagnosis:
                            measurements[-1]['diagnosis'] = lens_diagnosis.collect(
                                page, width, observed, checks.items, prefix)
                        if capture is not None:
                            image = page.screenshot(animations='disabled', timeout=5000)
                            filename = f'{width}x{height}-{index}.png'
                            with (capture / filename).open('xb') as handle:
                                handle.write(image)
                            screenshots.append({'file': filename, 'sha256': digest(image),
                                                'viewport': [width, height], 'state': name})
                finally:
                    context.close()
            checks.equal('browser.page_errors', errors, [])
            checks.equal('browser.denied_requests', len(denied), 0)
            return {'outcome': checks.outcome(), 'checks': checks.items,
                    'measurements': measurements, 'screenshots': screenshots,
                    'runtime': {'chromium': browser.version, 'playwright': version('playwright'),
                                'delivery': 'intercepted_local_bundle', 'viewports': VIEWPORTS},
                    'denied_requests': denied, 'pending': PENDING + (
                        ['filter interaction (no contract supplied)'] if contract is None else
                        ['complete keyboard traversal and visible focus']),
                    'limits': ['Clipping candidates require inspection; internal scrolling is not failure.',
                               'Only visible IMG load state and a bounded DOM geometry scan are measured.',
                               'Only intercepted requests are counted; CSP can prevent requests before interception.',
                               'Trusted synthetic code only; offline routing and CSP are not an OS sandbox.']}
        finally:
            browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--contract', type=Path)
    parser.add_argument('--chromium')
    parser.add_argument('--diagnosis', action='store_true', help='Collect optional bounded diagnostic observations')
    parser.add_argument('--trusted-local', action='store_true')
    args = parser.parse_args()
    report = {'schema': 'LENS-v1', 'completion_allowed': False}
    output_ready = False
    try:
        require(args.trusted_local, 'Explicit authorization for reviewed synthetic local code required')
        directory(args.output, private=True)
        separate(args.output, args.project)
        separate(args.output, args.run)
        separate(args.output, Path(__file__).resolve().parents[1])
        require(not any(args.output.iterdir()), 'Evidence directory must be empty')
        output_ready = True
        contract = None
        if args.contract:
            raw = read_regular(args.contract, limit=65536)
            contract = filter_contract(json.loads(raw))
            report['contract_sha256'] = digest(raw)
        data, before = snapshot(args.project, args.run)
        report['integrity'] = before
        report.update(evaluate(data, contract, args.chromium, args.output, args.diagnosis))
        _, after = snapshot(args.project, args.run)
        require(before == after, 'Source or CORE state changed during evaluation')
        report['integrity_unchanged'] = True
    except Exception as exc:
        report.update(outcome='blocked', error=str(exc), completion_allowed=False)
    if output_ready:
        try:
            with (args.output / 'report.json').open('x', encoding='utf-8') as handle:
                json.dump(report, handle, indent=2, ensure_ascii=True)
                handle.write('\n')
        except OSError as exc:
            report.update(outcome='blocked', error=str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return {'pass': 0, 'fail': 1, 'blocked': 2}[report['outcome']]


if __name__ == '__main__':
    raise SystemExit(main())
