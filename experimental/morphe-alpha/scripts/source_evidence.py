"""Limited source evidence, not a CSS cascade, JS runtime or visual audit."""
import re
from html.parser import HTMLParser

FEATURES = {
    'container-query': r'@container\b[^{}]*\{',
    'css-grid': r'(?:^|[;{])\s*display\s*:\s*(?:inline-)?grid\s*(?:!important\s*)?(?=[;}])',
    'media-query': r'@media\b[^{}]*\{',
}
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
CSS_WIDE = {'inherit', 'initial', 'unset', 'revert', 'revert-layer'}
SYSTEM_FONTS = set('serif,sans-serif,monospace,cursive,fantasy,system-ui,ui-serif,ui-sans-serif,ui-monospace,ui-rounded,emoji,math,fangsong,arial,georgia,verdana,tahoma,trebuchet ms,times new roman,courier new,helvetica,helvetica neue,segoe ui,calibri,-apple-system,blinkmacsystemfont'.split(','))


def clean(css):
    return re.sub(r'/\*.*?\*/', lambda m: '\n' * m[0].count('\n'), css, flags=re.S)


def mask_strings(css):
    return re.sub(r""""(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""", lambda m: ''.join('\n' if c == '\n' else ' ' for c in m[0]), css)


def inventory(root, styles):
    result = []
    for path, css in sorted(styles.items()):
        css = mask_strings(clean(css))
        for feature, pattern in FEATURES.items():
            match = re.search(pattern, css, re.I)
            if match:
                result.append(dict(feature=feature, file=str(path.relative_to(root)), line=css.count('\n', 0, match.start()) + 1))
    return result


def flat_rules(css):
    """Only unconditional flat rules; skip nested/conditional blocks."""
    masked = mask_strings(css)
    start = depth = opening = 0
    for i, char in enumerate(masked):
        if char == '{':
            if depth == 0:
                opening = i
            depth += 1
        elif char == '}' and depth:
            depth -= 1
            if depth == 0:
                raw = css[start:opening]
                if '{' not in masked[opening+1:i]:
                    yield raw.strip(), css[opening+1:i], css.count('\n', 0, start + len(raw)-len(raw.lstrip())) + 1
                start = i+1
        elif char == ';' and depth == 0:
            start = i+1


def declarations(body):
    return {m[1].lower(): m[2].strip() for m in re.finditer(r'(?:^|;)\s*([\w-]+)\s*:\s*([^;]+)', body)}


def color(value, variables):
    value = (value or '').strip().lower()
    ref = re.fullmatch(r'var\((--[\w-]+)\)', value)
    if ref:
        value = variables.get(ref[1], '').strip().lower()
    value = {'white': '#fff', 'black': '#000'}.get(value, value)
    if not re.fullmatch(r'#[0-9a-f]{3}(?:[0-9a-f]{3})?', value):
        return None
    digits = value[1:]
    return '#' + (''.join(c * 2 for c in digits) if len(digits) == 3 else digits)


def contrast(fg, bg):
    def luminance(hex_color):
        values = [int(hex_color[i:i+2], 16)/255 for i in (1, 3, 5)]
        values = [x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in values]
        return sum(x*y for x, y in zip(values, (0.2126, 0.7152, 0.0722)))
    a, b = sorted((luminance(fg), luminance(bg)))
    return (b+0.05)/(a+0.05)


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.nodes = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = (tag, dict(attrs), self.getpos()[0])
        self.nodes.append((node, tuple(self.stack)))
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def inspect(root, entry, html, scripts, styles):
    findings = []
    page = Page(html)
    rules = []
    variables = {}
    faces = set()

    def warn(rule, code, file, line, detail, action, **extra):
        findings.append(dict(rule=rule, code=code, file=file, line=line, detail=detail, action=action,
                             severity='warning', source='limited source inspection', evidence_status='inferred', **extra))

    for path, css in sorted(styles.items()):
        css = clean(css)
        for selector, raw, line in flat_rules(css):
            body = declarations(raw)
            file = str(path.relative_to(root))
            if selector == ':root':
                variables.update({k:v for k,v in body.items() if k.startswith('--')})
            if selector == '@font-face' and 'font-family' in body:
                faces.add(body['font-family'].strip('"\' ').lower())
            if re.fullmatch(r'(?:[.#][\w-]+|[a-zA-Z][\w-]*)', selector):
                rules.append((selector, body, file, line))

    # Direct color pairs on simple selectors; no computed styles, conditions or cascade proof.
    for selector, body, file, line in rules:
        fg = color(body.get('color'), variables)
        bg = color(body.get('background-color', body.get('background')), variables)
        if fg and bg and contrast(fg, bg) < 4.5:
            warn('CR-008', 'low_contrast_candidate', file, line,
                 f'{selector}: {fg} on {bg} = {contrast(fg,bg):.2f}:1; below 4.5:1 for normal text.',
                 'Confirm effective colors, text size and state in browser; repair if applicable.', ratio=round(contrast(fg,bg), 2))

    def matching(node):
        tag, attrs, _ = node
        names = {tag, *('.'+c for c in (attrs.get('class') or '').split())}
        if attrs.get('id'):
            names.add('#'+attrs['id'])
        return [r for r in rules if r[0] in names]

    def value(node, key):
        if 'style' in node[1]:
            return None
        options = [r for r in matching(node) if key in r[1]]
        # Refuse conflicting declarations rather than pretend to resolve specificity.
        values = {r[1][key] for r in options}
        same_selector = len({(r[0], r[2]) for r in options}) == 1
        return options[-1] if options and (len(values) == 1 or (same_selector and not any('!important' in v.lower() for v in values))) else None

    seen = set()
    for node, parents in page.nodes:
        tag, attrs, line = node
        if tag != 'label' or 'style' in attrs or any('style' in n[1] for n in parents):
            continue
        if any('color' in r[1] for r in matching(node)):
            continue
        form = next((n for n in reversed(parents) if n[0] == 'form'), None)
        if not form:
            continue
        bg_rule = value(form, 'background-color') or value(form, 'background')
        fg_rule = None
        for ancestor in reversed(parents):
            if any('color' in r[1] for r in matching(ancestor)):
                fg_rule = value(ancestor, 'color')
                break
        if not bg_rule or not fg_rule:
            continue
        fg = color(fg_rule[1]['color'], variables)
        bg = color(bg_rule[1].get('background-color', bg_rule[1].get('background')), variables)
        key = (form[2], fg, bg)
        if fg and bg and key not in seen and contrast(fg,bg) < 4.5:
            seen.add(key)
            warn('CR-008', 'inherited_label_contrast_candidate', entry, line,
                 f'Label may inherit {fg} over form {bg} ({contrast(fg,bg):.2f}:1).',
                 'Inspect computed label color and background; define a suitable foreground if needed.',
                 ratio=round(contrast(fg,bg),2), related={'file':bg_rule[2], 'line':bg_rule[3]})

    script_text = '\n'.join(scripts)
    for node, parents in page.nodes:
        tag, attrs, line = node
        ident = attrs.get('id')
        if tag != 'button' or not ident or 'disabled' in attrs or any(n[0] == 'form' for n in parents):
            continue
        if any(k in attrs for k in ('form','popovertarget','command','commandfor')) or any(k.startswith('on') for k in attrs):
            continue
        if ident not in script_text:
            warn('CR-007', 'button_binding_unverified', entry, line,
                 f'Button #{ident} has no literal ID reference in inspected scripts.',
                 'Verify activation manually; delegated/class-based handlers may be valid.')

    # Static IDREF screening only: runtime-created targets may be legitimate.
    ids = {attrs.get('id') for (_, attrs, _), _ in page.nodes if attrs.get('id')}
    for node, parents in page.nodes:
        tag, attrs, line = node
        if attrs.get('role') != 'tab' or any(n[0] == 'template' for n in parents):
            continue
        for target in dict.fromkeys((attrs.get('aria-controls') or '').split()):
            if target not in ids:
                warn('CR-015', 'tab_target_not_in_source', entry, line,
                     f'Tab aria-controls references absent source ID {target!r}.',
                     'Verify target in the rendered DOM for every state; use native filter buttons if no tab panels are needed.')

    # Any literal declaration suppresses this absence warning, but proves no ancestor.
    masked_styles = [(path, mask_strings(clean(css))) for path, css in sorted(styles.items())]
    declaration = re.compile(r'(?:^|[;{])\s*container(?:-type)?\s*:', re.I)
    size_query = re.compile(r'@container\b[^{}]*\(\s*(?:(?:min|max)-)?(?:width|height|inline-size|block-size)\s*(?=[:<>=)])[^{}]*\{', re.I)
    if not any(declaration.search(css) for _, css in masked_styles):
        for path, css in masked_styles:
            match = size_query.search(css)
            if match:
                warn('CR-016', 'size_query_container_unverified', str(path.relative_to(root)),
                     css.count('\n', 0, match.start()) + 1,
                     'Size query found without a literal container/container-type declaration in inspected linked CSS.',
                     'Verify a suitable query container in the computed ancestor chain; declarations may be inline, imported or dynamic.')

    for selector, body, file, line in rules:
        family = re.sub(r'\s*!important\s*$', '', body.get('font-family',''), flags=re.I).strip()
        ref = re.fullmatch(r'var\((--[\w-]+)\)', family)
        if ref:
            family = variables.get(ref[1],'').strip()
        if family.lower() in CSS_WIDE:
            continue
        first = family.split(',')[0].strip('"\' ').lower()
        if first and first not in SYSTEM_FONTS and first not in faces and re.fullmatch(r'[a-z][a-z0-9 -]*', first):
            warn('CR-009', 'font_source_unverified', file, line,
                 f'{selector}: {first} has no @font-face declaration in inspected styles.',
                 'Check local/system or authorized external font availability and fallback; do not download automatically.')
    return dict(findings=findings, source_features=inventory(root, styles))
