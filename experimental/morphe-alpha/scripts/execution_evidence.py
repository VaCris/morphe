"""Bounded serialization and explicit entry-link checks; never execute source."""
import re
from html.parser import HTMLParser

EXCLUDED = {'script', 'style', 'pre', 'code', 'textarea', 'template', 'noscript', 'kbd', 'samp'}
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
ESCAPE = re.compile(r'\\[rn]')


class EscapeNodes(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []
        self.count = 0
        self.line = None

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.stack:
            index = len(self.stack) - 1 - self.stack[::-1].index(tag)
            del self.stack[index:]

    def handle_data(self, data):
        if EXCLUDED.intersection(self.stack):
            return
        matches = ESCAPE.findall(data)
        if matches and not ESCAPE.sub('', data).strip():
            self.count += len(matches)
            if self.line is None:
                self.line = self.getpos()[0]


def html_escape(html):
    parser = EscapeNodes()
    parser.feed(html)
    parser.close()
    return (parser.count, parser.line) if parser.count >= 3 else (0, None)


def css_escape(css):
    # Only repeated apparent serialized newlines immediately before declarations
    # in essentially one physical line. Quoted strings/comments are not evidence.
    masked = re.sub(r"""\/\*.*?\*\/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""",
                    lambda m: ''.join('\n' if c == '\n' else ' ' for c in m[0]), css, flags=re.S)
    matches = list(re.finditer(r'[;{]\s*(?:\\[rn]\s*)+[-\w]+\s*:', masked))
    if len(matches) >= 3 and len(css.splitlines()) <= 2:
        return len(matches), masked.count('\n', 0, matches[0].start()) + 1
    return 0, None


def inspect(root, entry, html, styles, required_links, observed_links):
    findings = []

    def add(rule, code, file, line, detail, action):
        findings.append(dict(rule=rule, code=code, file=file, line=line, detail=detail,
                             action=action, severity='error', source='bounded static source evidence',
                             evidence_status='observed'))

    count, line = html_escape(html)
    if count:
        add('CR-010', 'literal_newline_markup', entry, line,
            f'{count} literal newline/carriage-return escapes in whitespace-only HTML text nodes outside code contexts.',
            'Read actual file; repair accidental serialization without changing intentional examples.')
    for path, css in sorted(styles.items()):
        count, line = css_escape(css)
        if count:
            add('CR-010', 'literal_newline_stylesheet', str(path.relative_to(root)), line,
                f'{count} declaration boundaries resemble serialized newline escapes in a nearly single-line stylesheet.',
                'Inspect and repair accidental serialization; do not replace escapes globally.')
    for name in required_links:
        if name not in observed_links:
            add('CR-011', 'required_entry_link_missing', entry, None,
                'Explicitly required direct stylesheet or executable script link not observed: ' + name,
                'Link the authorized local file directly from the entry; if an indirect import is intended, ask the maintainer to revise the contract.')
    return findings
