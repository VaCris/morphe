"""Read-only smoke checks for a static HTML entry, not a browser or WCAG audit."""
import argparse
import critic
import source_evidence
import execution_evidence
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.label_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'label':
            self.label_depth += 1
        self.tags.append((tag, dict(attrs), self.getpos()[0], self.label_depth > 0))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == 'label':
            self.label_depth = max(0, self.label_depth - 1)


def audit(root, entry, required, required_text=(), required_links=()):
    findings = []
    pending = ['visual_render', 'responsive_layout', 'functional_behavior',
               'keyboard_and_accessibility', 'contrast', 'asset_rights', 'design_quality']

    def add(code, file, line, detail, severity='error'):
        findings.append(dict(code=code, file=file, line=line, detail=detail, severity=severity))

    def local_file(name, base, source, line, missing):
        try:
            candidate = (base / name).resolve()
            if not candidate.is_relative_to(root):
                add('outside_project', source, line, name)
                return None
            if not candidate.is_file() or candidate.stat().st_size == 0:
                add(missing, source, line, name)
                return None
            return candidate
        except (OSError, RuntimeError, ValueError):
            add('unreadable_path', source, line, name)
            return None

    def read(path):
        try:
            return path.read_text(encoding='utf-8')
        except (OSError, UnicodeError):
            add('unreadable_file', str(path.relative_to(root)), None, 'Expected UTF-8 text')
            return None

    def asset(value, base, source, line):
        try:
            url = urlsplit(value)
        except ValueError:
            add('invalid_asset_url', source, line, value)
            return None
        if url.scheme in ('http', 'https') or url.netloc:
            # Do not expose query strings or credentials from remote asset URLs.
            add('external_asset_unverified', source, line, url.hostname or 'external host', 'warning')
            if 'external_assets' not in pending:
                pending.append('external_assets')
            return None
        if url.scheme == 'data' or (not url.path and url.fragment):
            return None
        if url.scheme or not url.path:
            add('unsupported_asset_url', source, line, 'Unsupported or empty asset URL', 'warning')
            return None
        path = unquote(url.path)
        return local_file(path.lstrip('/') if path.startswith('/') else path,
                          root if path.startswith('/') else base, source, line, 'missing_asset')

    paths = {}
    script_modes = {}
    critic_styles = {}
    observed_links = {'css': set(), 'js': set()}
    html = None
    for name in dict.fromkeys([entry, *required]):
        paths[name] = local_file(name, root, name, None, 'missing_deliverable')
    if paths[entry] is not None:
        html = read(paths[entry])
        if html is not None:
            page = Page()
            page.feed(html)
            page.close()
            ids = set()
            labels = {a.get('for') for tag, a, _, _ in page.tags if tag == 'label' and a.get('for')}
            for _, a, line, _ in page.tags:
                if a.get('id'):
                    if a['id'] in ids:
                        add('duplicate_id', entry, line, a['id'])
                    ids.add(a['id'])
            has_base = any(tag == 'base' and 'href' in a for tag, a, _, _ in page.tags)
            if has_base:
                add('unsupported_base', entry, None, 'Resolve base-dependent URLs in a browser')
            styles = set()
            for tag, a, line, wrapped in page.tags:
                if tag in ('input', 'textarea', 'select') and not (
                    tag == 'input' and (a.get('type') or '').lower() in ('hidden', 'submit', 'reset', 'button', 'image')
                ):
                    labelled = (a.get('aria-labelledby') or '').split()
                    if not (wrapped or a.get('id') in labels or (a.get('aria-label') or '').strip()
                            or (labelled and all(x in ids for x in labelled))):
                        add('missing_label', entry, line, a.get('id') or tag)
                href = a.get('href') or ''
                if has_base:
                    continue
                if tag == 'a' and href.startswith('#') and len(href) > 1 and unquote(href[1:]) not in ids:
                    add('missing_fragment', entry, line, href)
                if tag in ('img', 'script', 'source', 'video', 'audio') and 'src' in a:
                    resource = asset(a['src'] or '', paths[entry].parent, entry, line)
                    kind = (a.get('type') or '').strip().lower()
                    if tag == 'script' and resource is not None and kind in ('', 'module', 'text/javascript', 'application/javascript', 'text/ecmascript', 'application/ecmascript'):
                        observed_links['js'].add(resource)
                        script_modes.setdefault(resource, set()).add('module' if kind == 'module' else 'commonjs')
                if tag == 'link' and 'stylesheet' in (a.get('rel') or '').lower().split():
                    css = asset(href, paths[entry].parent, entry, line)
                    if css is not None:
                        styles.add(css)
                        observed_links['css'].add(css)
            for css in sorted(styles):
                content = read(css)
                if content is None:
                    continue
                critic_styles[css] = content
                # Limited literal url() scan; not a complete CSS parser.
                content = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group().count('\n'), content, flags=re.S)
                for match in re.finditer(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)''', content, re.I):
                    value = next(x for x in match.groups() if x is not None).strip()
                    asset(value, css.parent, str(css.relative_to(root)), content.count('\n', 0, match.start()) + 1)
    for path in paths.values():
        if path is not None and path.suffix.lower() in ('.js', '.mjs', '.cjs') and path not in script_modes:
            script_modes[path] = {'module' if path.suffix.lower() == '.mjs' else 'commonjs'}
    # Required direct links are a maintainer contract, not a universal JS module rule.
    links = {name for name in required_links if paths.get(name) is not None and paths[name] in observed_links['css' if Path(name).suffix.lower() == '.css' else 'js']}
    findings.extend(execution_evidence.inspect(root, entry, html or '', critic_styles, required_links, links))
    evidence = critic.inspect(root, entry, html or '', script_modes, critic_styles, required_text)
    findings.extend(evidence['findings'])
    pending.extend(evidence['pending'])
    script_sources = [read(path) for path in sorted(script_modes)]
    source = source_evidence.inspect(root, entry, html or '', [s for s in script_sources if s is not None], critic_styles)
    findings.extend(source['findings'])
    failed = any(item['severity'] == 'error' for item in findings)
    return dict(status='issues_found' if failed else 'no_static_errors', findings=findings,
                pending=pending, critic_checks=evidence['checks'], source_features=source['source_features'], scope='Static HTML, literal linked CSS/JS, declared JavaScript syntax and explicit source-text and entry-link contracts; no browser')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--entry', default='index.html')
    parser.add_argument('--require', action='append', default=[])
    parser.add_argument('--require-text', action='append', default=[])
    parser.add_argument('--require-linked', action='append', default=[], help='Declared CSS or JS file required as direct local entry link')
    args = parser.parse_args()
    root = args.project.resolve()
    if not root.is_dir() or any(Path(x).is_absolute() or not x.strip() for x in [args.entry, *args.require]):
        parser.error('Expected an existing project and relative file paths')
    if any(not critic.normalize(value) for value in args.require_text):
        parser.error('Required text must not be empty')
    if any(name not in args.require or Path(name).suffix.lower() not in ('.css','.js','.mjs','.cjs') for name in args.require_linked):
        parser.error('--require-linked must name a declared CSS/JS --require file')
    report = audit(root, args.entry, args.require, args.require_text, tuple(dict.fromkeys(args.require_linked)))
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return int(report['status'] == 'issues_found')


if __name__ == '__main__':
    raise SystemExit(main())
