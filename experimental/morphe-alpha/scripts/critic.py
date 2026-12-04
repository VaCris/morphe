"""Bounded source critic; no browser execution or semantic design scoring."""
import os
import re
import shutil
import subprocess
import unicodedata
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
SKIP = {'head', 'script', 'style', 'template', 'noscript'}
BLOCK = set('address article aside blockquote br div footer h1 h2 h3 h4 h5 h6 header hr li main nav p section td tr'.split())


def normalize(value):
    return ' '.join(unicodedata.normalize('NFC', value).split())


class Source(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.images = []
        self.words = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        hidden = tag in SKIP or 'hidden' in attrs or any(item[2] for item in self.stack)
        if not hidden:
            if tag in BLOCK:
                self.words.append(' ')
            if tag == 'img' and attrs.get('src'):
                classes = set().union(*(item[1] for item in self.stack))
                self.images.append((attrs['src'], self.getpos()[0], classes))
        if tag not in VOID:
            self.stack.append((tag, set((attrs.get('class') or '').split()), hidden))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break
        if tag in BLOCK:
            self.words.append(' ')

    def handle_data(self, data):
        if not any(item[2] for item in self.stack):
            self.words.append(data)


def local_url(root, base, value):
    try:
        url = urlsplit(value)
        if url.scheme or url.netloc or not url.path:
            return None
        path = unquote(url.path)
        resolved = ((root / path.lstrip('/')) if path.startswith('/') else (base / path)).resolve()
        return resolved if resolved.is_relative_to(root) else None
    except (OSError, ValueError, RuntimeError):
        return None


def inspect(root, entry, html, scripts, styles, required_text):
    findings = []
    checks = []

    def add(rule, code, file, line, detail, action, severity='error', **extra):
        findings.append(dict(rule=rule, code=code, file=file, line=line, detail=detail,
                             action=action, severity=severity, **extra))

    # Node reads source via stdin in explicit parse mode. Never load/execute project code.
    node = shutil.which('node')
    env = {key: value for key, value in os.environ.items() if not key.startswith('NODE_')}
    for path, modes in sorted(scripts.items()):
        name = str(path.relative_to(root))
        for mode in sorted(modes):
            status = 'unavailable'
            try:
                if node is None:
                    raise OSError('Node.js not found')
                result = subprocess.run([node, '--check', '--input-type=' + mode],
                                        input=path.read_bytes(), capture_output=True, env=env, timeout=4)
                if result.returncode == 0:
                    status = 'passed'
                else:
                    stderr = result.stderr.decode('utf-8', errors='replace')
                    diagnostic = re.search(r'^SyntaxError: [^\r\n]*', stderr, re.M)
                    if not diagnostic:
                        raise OSError('Node parser did not return a syntax diagnostic')
                    location = re.search(r'^\[stdin\]:(\d+)', stderr, re.M)
                    add('CR-001', 'javascript_syntax_error', name,
                        int(location[1]) if location else None, diagnostic[0][:240],
                        'Repair syntax and rerun CHECK.', source='node --check', evidence_status='observed')
                    status = 'failed'
            except (OSError, subprocess.TimeoutExpired):
                add('CR-001', 'javascript_check_unavailable', name, None,
                    'Node parser unavailable or failed to complete.', 'Restore the trusted Node parser and rerun CHECK.',
                    source='node --check', evidence_status='unavailable')
            checks.append(dict(rule='CR-001', file=name, mode=mode, status=status))

    page = Source(html)
    # Literal single-class selectors only. Evidence of reuse, NOT of rendered duplication.
    for path, css in sorted(styles.items()):
        css = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group().count('\n'), css, flags=re.S)
        for rule in re.finditer(r'(?:^|(?<=\}))\s*\.([\w-]+)\s*\{([^{}]*)\}', css):
            for background in re.finditer(r'(?:^|;)\s*background(?:-image)?\s*:\s*([^;]+)', rule[2], re.I):
                for url in re.finditer(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)''', background[1], re.I):
                    target = local_url(root, path.parent, next(x for x in url.groups() if x is not None).strip())
                    if target is None:
                        continue
                    for src, line, classes in page.images:
                        if rule[1] in classes and local_url(root, (root / entry).parent, src) == target:
                            add('CR-002', 'duplicate_component_media', entry, line,
                                'Image and ancestor .' + rule[1] + ' background reference the same local asset.',
                                'Inspect whether reuse is intentional; verify layering and geometry in browser.', 'warning',
                                source='HTML ancestry and literal CSS selector/URL', evidence_status='observed',
                                related={'file': str(path.relative_to(root)), 'line': css.count('\n', 0, rule.start(1)) + 1})

    source_text = normalize(''.join(page.words))
    for fragment in required_text:
        found = bool(normalize(fragment)) and normalize(fragment) in source_text
        checks.append(dict(rule='CR-005', file=entry, status='passed' if found else 'failed'))
        if not found:
            add('CR-005', 'required_text_missing', entry, None,
                'Maintainer-required literal text absent: ' + fragment,
                'Restore the authorized literal text or ask the maintainer to revise the contract.',
                source='HTML text nodes', evidence_status='observed')
    return dict(findings=findings, checks=checks,
                pending=['semantic_plan_alignment', 'review_evidence_validation', 'inline_and_dynamic_javascript'])
