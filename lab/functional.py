"""Read-only, local synthetic browser evaluation; not a security sandbox."""
import argparse
import hashlib
import json
import re
import sys
from importlib.metadata import version
from pathlib import Path

FILES = ('index.html', 'style.css', 'script.js')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_regular(path, limit=2 * 1024 * 1024):
    require(path.is_file() and not path.is_symlink() and path.resolve() == path,
            'Expected canonical regular file: ' + path.name)
    require(path.stat().st_size <= limit, 'File exceeds limit: ' + path.name)
    data = path.read_bytes()
    require(len(data) <= limit, 'File exceeds limit: ' + path.name)
    return data


def snapshot(project, run):
    require(project.is_absolute() and project.resolve() == project and project.is_dir(), 'Canonical project required')
    require(run.is_absolute() and run.resolve() == run and run.is_dir(), 'Canonical RUN required')
    require(not run.is_relative_to(project) and not project.is_relative_to(run), 'Project and RUN must be separate')
    raw = read_regular(run / 'state.json')
    state = json.loads(raw)
    require(state.get('version') == 6 and state.get('project') == str(project), 'Unsupported or wrong CORE state')
    require(state.get('capability_mode') == 'implementation' and state.get('state') in ('checked', 'reviewed', 'candidate_pending_external_review'), 'Checked implementation required')
    require(state.get('blockers') == [] and state.get('qa', {}).get('status') == 'no_static_errors', 'Unresolved CORE blockers')
    require(set(state.get('files', [])) == set(FILES) and not state.get('protect'), 'Pilot supports exactly three declared files and no protected paths')
    data = {name: read_regular(project / name) for name in FILES}
    hashes = {name: digest(value) for name, value in data.items()}
    require(state.get('checked') == {'files': hashes, 'protected': {}}, 'Source differs from checked CORE fingerprints')
    return data, {'state_sha256': digest(raw), 'files': hashes, 'core_state': state['state']}


def bundle(data):
    """Only the historical direct-link fixture format; no general HTML rewriting."""
    html, css, js = (data[name].decode('utf-8') for name in FILES)
    require(not re.search(r'</style', css, re.I) and not re.search(r'</script', js, re.I), 'Cannot safely inline closing tag')
    require(len(re.findall(r'<link\b', html, re.I)) == 1 and len(re.findall(r'<script\b', html, re.I)) == 1, 'Unsupported entry resource layout')
    html, n = re.subn(r'<link\s+rel="stylesheet"\s+href="style\.css"\s*/?>', lambda _: '<style>' + css + '</style>', html, flags=re.I)
    require(n == 1, 'Expected direct style.css link')
    html, n = re.subn(r'<script\s+src="script\.js"\s*>\s*</script\s*>', lambda _: '<script>' + js + '</script>', html, flags=re.I)
    require(n == 1, 'Expected direct script.js link')
    csp = '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; img-src data:; connect-src \'none\'; base-uri \'none\'; form-action \'none\'">'
    html, n = re.subn(r'<head\s*>', lambda m: m[0] + csp, html, count=1, flags=re.I)
    require(n == 1, 'Expected head element')
    return html


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, passed, observed=None, expected=None):
        self.items.append({'id': name, 'status': 'blocked' if passed is None else 'pass' if passed else 'fail',
                           'observed': observed, 'expected': expected})

    def equal(self, name, observed, expected):
        self.add(name, observed == expected, observed, expected)

    def outcome(self):
        return 'fail' if any(x['status'] == 'fail' for x in self.items) else 'blocked' if any(x['status'] == 'blocked' for x in self.items) else 'pass'


def browser_evaluate(html, adapter, executable=None):
    from playwright.sync_api import sync_playwright
    from lab.pulse_contract import evaluate, CANVAS_PROBE
    checks = Checks()
    errors, requests = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=executable, headless=True)
        try:
            for width, height, mobile in [(1440, 900, False), (390, 844, True), (320, 568, True)]:
                context = browser.new_context(viewport={'width': width, 'height': height},
                                              is_mobile=mobile, has_touch=mobile, device_scale_factor=1,
                                              offline=True, service_workers='block')
                try:
                    context.route('**/*', lambda route: (requests.append(route.request.url), route.abort()))
                    page = context.new_page()
                    page.set_default_timeout(3000)
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.on('dialog', lambda dialog: dialog.dismiss())
                    if adapter == 'list-canvas':
                        page.evaluate(CANVAS_PROBE)
                    page.set_content(html, wait_until='load', timeout=5000)
                    prefix = str(width)
                    sizes = page.evaluate('''() => ({layout: innerWidth, document: document.documentElement.scrollWidth,
                        visual: visualViewport.width, scale: visualViewport.scale})''')
                    checks.add(prefix + '.viewport', abs(sizes['layout'] - width) <= 1 and abs(sizes['scale'] - 1) < .01, sizes, {'layout': width, 'scale': 1})
                    checks.add(prefix + '.overflow', sizes['document'] <= sizes['layout'] + 1, sizes)
                    if not mobile:
                        evaluate(page, adapter, checks)
                finally:
                    context.close()
            checks.equal('browser.page_errors', errors, [])
            checks.equal('browser.blocked_requests', len(requests), 0)
            return checks, {'chromium': browser.version, 'playwright': version('playwright'), 'delivery': 'in_memory_inline',
                            'viewports': [[1440, 900], [390, 844], [320, 568]]}
        finally:
            browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--adapter', choices=('list-canvas', 'text-table'), required=True)
    parser.add_argument('--chromium', help='Existing Chromium executable; no automatic install')
    parser.add_argument('--trusted-local', action='store_true', help='Explicitly authorize execution of reviewed local synthetic JavaScript')
    args = parser.parse_args()
    try:
        require(args.trusted_local, 'Only reviewed synthetic local code; explicitly pass --trusted-local')
        data, before = snapshot(args.project, args.run)
        checks, runtime = browser_evaluate(bundle(data), args.adapter, args.chromium)
        _, after = snapshot(args.project, args.run)
        require(before == after, 'Source or CORE state changed during evaluation')
        report = {'contract': 'PULSE-functional-v1', 'adapter': args.adapter, 'outcome': checks.outcome(),
                  'completion_allowed': False, 'integrity': before, 'runtime': runtime, 'checks': checks.items,
                  'pending': ['HTTP delivery', 'full accessibility/contrast', 'visual quality', 'relative-time clarity', 'empty result (no empty status in supplied fixture)', 'summary semantics', 'external review']}
        print(json.dumps(report, indent=2, ensure_ascii=True))
        return 0 if report['outcome'] == 'pass' else 1 if report['outcome'] == 'fail' else 2
    except Exception as exc:
        print(json.dumps({'outcome': 'blocked', 'completion_allowed': False, 'error': str(exc)}, ensure_ascii=True))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
